"""SQLite; single process. Transactions do not yield while changing money or capacity."""
import sqlite3, os, json, secrets
from datetime import datetime, timezone, timedelta, date
import config
C = None

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def rows(sql, args=()): return [dict(r) for r in C.execute(sql,args).fetchall()]
def one(sql,args=()):
    r=C.execute(sql,args).fetchone(); return dict(r) if r else None
def run(sql,args=()): return C.execute(sql,args).lastrowid
def insert(table, **kw): return run(f"INSERT INTO {table} ({','.join(kw)}) VALUES ({','.join('?' for _ in kw)})",tuple(kw.values()))
def update(table, key, value, allowed, **kw):
    if not kw.keys() <= set(allowed.split()): raise ValueError('invalid column')
    if kw: run(f"UPDATE {table} SET "+','.join(k+'=?' for k in kw)+f' WHERE {key}=?',(*kw.values(),value))
def new_public_id():
    for _ in range(1000):
        candidate=str(100000+secrets.randbelow(900000))
        if not one('SELECT tg_id FROM users WHERE public_id=?',(candidate,)): return candidate
    raise RuntimeError('Public ID allocation unavailable')

async def init():
    global C
    os.makedirs(os.path.dirname(config.DB_PATH) or '.',exist_ok=True)
    C=sqlite3.connect(config.DB_PATH,isolation_level=None); C.row_factory=sqlite3.Row
    C.execute('PRAGMA journal_mode=WAL'); C.execute('PRAGMA foreign_keys=ON'); C.execute('PRAGMA busy_timeout=5000')
    C.executescript('''
    CREATE TABLE IF NOT EXISTS users(tg_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT, phone TEXT, lang TEXT DEFAULT 'uz', referrer INTEGER, bonus_used INTEGER DEFAULT 0, intro_sent INTEGER DEFAULT 0, blocked_bot INTEGER DEFAULT 0, banned INTEGER DEFAULT 0, created_at TEXT NOT NULL, profile_name TEXT, gender TEXT, age INTEGER, public_id TEXT UNIQUE, balance INTEGER NOT NULL DEFAULT 0 CHECK(balance>=0));
    CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY, tg_id INTEGER NOT NULL REFERENCES users(tg_id), name TEXT, phone TEXT, doctor TEXT, stage TEXT, wanted_time TEXT, scheduled_at TEXT, price INTEGER, used_bonus INTEGER DEFAULT 0, ref_discount INTEGER DEFAULT 0, status TEXT DEFAULT 'new', handled_by TEXT, created_at TEXT NOT NULL, prepaid INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS callbacks(id INTEGER PRIMARY KEY,tg_id INTEGER,name TEXT,phone TEXT,status TEXT DEFAULT 'new',handled_by TEXT,created_at TEXT);
    CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY,tg_id INTEGER,question TEXT,answer TEXT,created_at TEXT);
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
    CREATE TABLE IF NOT EXISTS reminders(id INTEGER PRIMARY KEY,app_id INTEGER,at TEXT,kind TEXT,sent INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS app_messages(app_id INTEGER,chat_id INTEGER,message_id INTEGER,UNIQUE(app_id,chat_id,message_id));
    CREATE TABLE IF NOT EXISTS media(id INTEGER PRIMARY KEY,section TEXT,title TEXT,kind TEXT,file TEXT,status TEXT DEFAULT 'processing');
    CREATE TABLE IF NOT EXISTS support(id INTEGER PRIMARY KEY,tg_id INTEGER REFERENCES users(tg_id),sender TEXT,text TEXT,created_at TEXT);
    CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY,tg_id INTEGER REFERENCES users(tg_id),amount INTEGER CHECK(amount>0),method TEXT,reference TEXT UNIQUE,status TEXT DEFAULT 'pending',created_at TEXT,reviewed_by INTEGER);
    CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY,tg_id INTEGER,delta INTEGER,reason TEXT,ref TEXT UNIQUE,created_at TEXT);
    CREATE TABLE IF NOT EXISTS rooms(id INTEGER PRIMARY KEY,name TEXT,kind TEXT,capacity INTEGER CHECK(capacity>0),active INTEGER DEFAULT 1);
    CREATE TABLE IF NOT EXISTS reservations(id INTEGER PRIMARY KEY,tg_id INTEGER,room_id INTEGER,start TEXT,end TEXT,status TEXT DEFAULT 'pending',price INTEGER,created_at TEXT);
    CREATE INDEX IF NOT EXISTS ix_support ON support(tg_id,id);
    CREATE INDEX IF NOT EXISTS ix_apps ON appointments(tg_id,status);
    ''')
    # Only known, additive columns can be migrated. Never infer renamed old fields.
    new_cols={'users':{'profile_name':'TEXT','gender':'TEXT','age':'INTEGER','public_id':'TEXT','balance':'INTEGER NOT NULL DEFAULT 0 CHECK(balance>=0)'},'appointments':{'prepaid':'INTEGER DEFAULT 0'}}
    required={'users':'tg_id username full_name phone lang referrer bonus_used intro_sent blocked_bot banned created_at','appointments':'id tg_id name phone doctor stage wanted_time scheduled_at price used_bonus ref_discount status handled_by created_at'}
    for table, expected in required.items():
        have={r['name'] for r in rows(f'PRAGMA table_info({table})')}
        missing=set(expected.split())-have
        if missing: raise RuntimeError(f'Old database requires reviewed migration: {table}: {sorted(missing)}')
    C.execute('BEGIN IMMEDIATE')
    try:
        for table, cols in new_cols.items():
            have={r['name'] for r in rows(f'PRAGMA table_info({table})')}
            for k,typ in cols.items():
                if k not in have: C.execute(f'ALTER TABLE {table} ADD COLUMN {k} {typ}')
        for u in rows('SELECT tg_id FROM users WHERE public_id IS NULL'):
            run('UPDATE users SET public_id=? WHERE tg_id=?',(new_public_id(),u['tg_id']))
        C.execute('CREATE UNIQUE INDEX IF NOT EXISTS ux_user_public_id ON users(public_id)')
        C.commit()
    except BaseException: C.rollback(); raise
async def close():
    global C
    if C: C.close(); C=None
async def upsert_user(uid,username,full_name,ref=None):
    if ref==uid or not ref or not await get_user(ref): ref=None
    run('INSERT INTO users(tg_id,username,full_name,referrer,public_id,created_at) VALUES(?,?,?,?,?,?) ON CONFLICT(tg_id) DO UPDATE SET username=excluded.username,full_name=excluded.full_name',(uid,username,full_name,ref,new_public_id(),now()))
async def get_user(uid): return one('SELECT * FROM users WHERE tg_id=?',(uid,))
async def update_user(uid,**kw): update('users','tg_id',uid,'phone lang bonus_used intro_sent blocked_bot banned profile_name gender age',**kw)
async def ref_count(uid): return one('SELECT count(*) n FROM users WHERE referrer=? AND profile_name IS NOT NULL',(uid,))['n']
async def list_users(limit=100): return rows('SELECT * FROM users ORDER BY created_at DESC LIMIT ?',(limit,))
async def active_user_ids(): return [r['tg_id'] for r in rows('SELECT tg_id FROM users WHERE blocked_bot=0 AND banned=0')]
async def get_setting(key,default=None):
    r=one('SELECT value FROM settings WHERE key=?',(key,)); return r['value'] if r else default
async def set_setting(key,value): run('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(key,str(value)))
async def create_appointment(**kw): return insert('appointments',created_at=now(),**kw)
async def get_appointment(aid): return one('SELECT * FROM appointments WHERE id=?',(aid,))
async def update_appointment(aid,**kw): update('appointments','id',aid,'status handled_by wanted_time scheduled_at doctor prepaid',**kw)
async def list_appointments(status=None,today=False,limit=100):
    sql='SELECT * FROM appointments WHERE 1=1'; args=[]
    if status: sql+=' AND status=?'; args.append(status)
    if today:
        d=datetime.now(config.TZ).date(); a=datetime.combine(d,datetime.min.time(),config.TZ).astimezone(timezone.utc); b=a+timedelta(days=1)
        sql+=' AND scheduled_at>=? AND scheduled_at<?'; args.extend([a.isoformat(timespec='seconds'),b.isoformat(timespec='seconds')])
    return rows(sql+' ORDER BY id DESC LIMIT ?',(*args,limit))
async def add_app_msg(aid,chat,mid): run('INSERT OR IGNORE INTO app_messages VALUES(?,?,?)',(aid,chat,mid))
async def app_msgs(aid): return rows('SELECT * FROM app_messages WHERE app_id=?',(aid,))
async def clear_reminders(aid): run('DELETE FROM reminders WHERE app_id=?',(aid,))
async def add_reminder(aid,at,kind): return insert('reminders',app_id=aid,at=at,kind=kind)
async def due_reminders(): return rows("SELECT r.id rid,r.kind,a.tg_id,a.scheduled_at FROM reminders r JOIN appointments a ON a.id=r.app_id WHERE r.sent=0 AND r.at<=? AND a.status IN ('accepted','confirmed')",(now(),))
async def mark_reminder_sent(rid): run('UPDATE reminders SET sent=1 WHERE id=?',(rid,))
async def open_callback(uid): return one("SELECT * FROM callbacks WHERE tg_id=? AND status='new'",(uid,))
async def create_callback(uid,name,phone): return insert('callbacks',tg_id=uid,name=name,phone=phone,created_at=now())
async def list_callbacks(limit=100): return rows('SELECT * FROM callbacks ORDER BY id DESC LIMIT ?',(limit,))
async def update_callback(cid,**kw): update('callbacks','id',cid,'status handled_by',**kw)
async def add_question(uid,text): return insert('questions',tg_id=uid,question=text,created_at=now())
async def get_question(qid): return one('SELECT * FROM questions WHERE id=?',(qid,))
async def update_question(qid,**kw): update('questions','id',qid,'answer',**kw)
async def list_questions(limit=50): return rows('SELECT q.*,u.full_name,u.username,u.phone FROM questions q JOIN users u USING(tg_id) ORDER BY q.id DESC LIMIT ?',(limit,))
async def add_media(section,title,kind,file): return insert('media',section=section,title=title,kind=kind,file=file)
async def get_media(mid): return one('SELECT * FROM media WHERE id=?',(mid,))
async def list_media(ready_only=True): return rows('SELECT * FROM media '+("WHERE status='ready' " if ready_only else '')+'ORDER BY id DESC')
async def delete_media(mid): run('DELETE FROM media WHERE id=?',(mid,))
async def stats():
    def n(sql,args=()): return C.execute(sql,args).fetchone()[0]
    d=datetime.now(config.TZ); start=d.replace(day=1,hour=0,minute=0,second=0,microsecond=0).astimezone(timezone.utc).isoformat(timespec='seconds'); day=d.replace(hour=0,minute=0,second=0,microsecond=0).astimezone(timezone.utc).isoformat(timespec='seconds')
    s={'users':n('SELECT count(*) FROM users'),'users_today':n('SELECT count(*) FROM users WHERE created_at>=?',(day,)),'apps_total':n('SELECT count(*) FROM appointments'),'apps_month':n('SELECT count(*) FROM appointments WHERE created_at>=?',(start,)),'patients_month':n('SELECT count(DISTINCT tg_id) FROM appointments WHERE created_at>=?',(start,)),'apps_today':len(await list_appointments(today=True,limit=100000)),'calls_new':n("SELECT count(*) FROM callbacks WHERE status='new'"),'questions':n('SELECT count(*) FROM questions')}
    for k in ('new','accepted','rejected','time_changed','confirmed'): s['apps_'+k]=n('SELECT count(*) FROM appointments WHERE status=?',(k,))
    return s
async def support_add(uid,sender,text): return insert('support',tg_id=uid,sender=sender,text=text,created_at=now())
async def support_list(uid): return list(reversed(rows('SELECT * FROM support WHERE tg_id=? ORDER BY id DESC LIMIT 200',(uid,))))
async def payment_request(uid,amount,method,reference): return insert('payments',tg_id=uid,amount=amount,method=method,reference=reference,created_at=now())
def ledger(uid,delta,reason,ref):
    insert('ledger',tg_id=uid,delta=delta,reason=reason,ref=ref,created_at=now())
    cur=C.execute('UPDATE users SET balance=balance+? WHERE tg_id=? AND balance+?>=0',(delta,uid,delta))
    if cur.rowcount!=1: raise ValueError('insufficient_balance')
async def payment_review(pid,actor,approve):
    C.execute('BEGIN IMMEDIATE')
    try:
        p=one('SELECT * FROM payments WHERE id=?',(pid,))
        if not p or p['status']!='pending': raise ValueError('already_reviewed')
        if approve: ledger(p['tg_id'],p['amount'],'verified_transfer',f'top:{pid}')
        run('UPDATE payments SET status=?,reviewed_by=? WHERE id=?',('approved' if approve else 'rejected',actor,pid)); C.commit()
    except BaseException: C.rollback(); raise
async def book_atomic(uid,name,doctor,stage,wanted,scheduled,prepay=False):
    C.execute('BEGIN IMMEDIATE')
    try:
        u=await get_user(uid); bonus=not u['bonus_used']; refs=min(await ref_count(uid)*config.REF_DISCOUNT_PER_FRIEND,config.MAX_REF_DISCOUNT); price=(config.PRICE_BOT if bonus else config.PRICE_NORMAL)*(100-refs)//100
        if scheduled and one("SELECT id FROM appointments WHERE tg_id=? AND scheduled_at=? AND status!='rejected'",(uid,scheduled)): raise ValueError('duplicate_booking')
        aid=await create_appointment(tg_id=uid,name=name,phone=u['phone'],doctor=doctor,stage=stage,wanted_time=wanted,scheduled_at=scheduled,price=price,used_bonus=int(bonus),ref_discount=refs,prepaid=price if prepay else 0)
        if prepay: ledger(uid,-price,'appointment',f'app:{aid}')
        if bonus: await update_user(uid,bonus_used=1)
        C.commit(); return aid,price,bonus,refs
    except BaseException: C.rollback(); raise
async def reject_atomic(aid,who):
    C.execute('BEGIN IMMEDIATE')
    try:
        a=await get_appointment(aid)
        if not a or a['status']=='rejected': raise ValueError('already_rejected')
        if a['prepaid']: ledger(a['tg_id'],a['prepaid'],'refund',f'refund:{aid}')
        await update_appointment(aid,status='rejected',handled_by=who,prepaid=0); await clear_reminders(aid)
        if a['used_bonus']: await update_user(a['tg_id'],bonus_used=0)
        C.commit()
    except BaseException: C.rollback(); raise
async def reserve(uid,rid,start,end):
    C.execute('BEGIN IMMEDIATE')
    try:
        r=one('SELECT * FROM rooms WHERE id=? AND active=1',(rid,))
        if not r: raise ValueError('room_not_found')
        # Check capacity for each requested day, not just total overlapping bookings.
        d=date.fromisoformat(start); e=date.fromisoformat(end)
        if d<datetime.now(config.TZ).date() or not 1 <= (e-d).days <= 30: raise ValueError('bad_dates')
        if one("SELECT id FROM reservations WHERE tg_id=? AND start<? AND end>? AND status IN ('pending','confirmed')",(uid,end,start)): raise ValueError('duplicate_reservation')
        for i in range((e-d).days):
            day=(d+timedelta(days=i)).isoformat()
            n=one("SELECT count(*) n FROM reservations WHERE room_id=? AND start<=? AND end>? AND status IN ('pending','confirmed')",(rid,day,day))['n']
            if n>=r['capacity']: raise ValueError('room_full')
        price=(config.PRICE_WARD_NORMAL if r['kind']=='normal' else config.PRICE_WARD_LUX)*(e-d).days
        i=insert('reservations',tg_id=uid,room_id=rid,start=start,end=end,price=price,created_at=now()); C.commit(); return i
    except BaseException: C.rollback(); raise
