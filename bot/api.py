"""Mini ilova (veb-sayt) uchun API.

Xavfsizlik: sayt Telegram WebApp'ning initData qiymatini "Authorization: tma <initData>" sarlavhasida yuboradi.
Server uni bot tokeni bilan tekshiradi (HMAC) va ID bo'yicha ruxsat beradi:
  user  — hamma botdan foydalanuvchilar (qabul, qo'ng'iroq, AI, ovoz, support)
  admin — config.ADMINS (arizalar, qo'ng'iroqlar, savollar, rassilka...)
  owner — config.OWNER_ID (rasm/video yuklash, e'lon)
Tugmani yashirish yetarli emas — asosiy tekshiruv shu yerda, serverda.
"""
import asyncio
import hashlib
import hmac
import html
import json
import logging
import os
import re
import sqlite3
import uuid
import io
from content import DEFAULTS
from localization import LANGUAGES, localized_blocks
from theme import DEFAULT_THEME, validate_theme
import time
from urllib.parse import parse_qsl

from aiohttp import web

import actions
import config
import db
import media_store
import services as sv
from texts import tr

log = logging.getLogger("humo")
WEB_HISTORY: dict[int, list[dict]] = {}
TTS_DIR = os.path.join(os.path.dirname(config.DB_PATH) or ".", "tts")
DOCTOR_KEYS = tuple(config.DOCTORS)


# ------------------------------------------------------------ autentifikatsiya
def verify_init_data(init_data: str) -> dict | None:
    try:
        if not config.BOT_TOKEN or not init_data or len(init_data) > 16384:
            return None
        fields = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True, max_num_fields=32)
        pairs = dict(fields)
        if len(fields) != len(pairs):
            return None
        received = pairs.pop("hash", None)
        if not received:
            return None
        check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", config.BOT_TOKEN.encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(hmac.new(secret, check.encode(), hashlib.sha256).hexdigest(), received):
            return None
        if not -60 <= time.time() - int(pairs.get("auth_date", "0")) <= 86400:
            return None
        user = json.loads(pairs["user"])
        if not isinstance(user, dict) or type(user.get("id")) is not int or user["id"] <= 0:
            return None
        return user
    except (ValueError, KeyError, TypeError):
        return None


def err(code: str, status: int = 400, **extra) -> web.Response:
    return web.json_response({"error": code, **extra}, status=status)


def guard(level: str = "user"):
    def deco(handler):
        async def wrapper(request: web.Request):
            header = request.headers.get("Authorization", "")
            tgu = verify_init_data(header[4:]) if header.startswith("tma ") else None
            if not isinstance(tgu,dict) or type(tgu.get("id")) is not int:
                return err("unauthorized", 401)
            uid = tgu["id"]
            if (level in ("admin", "owner") and uid not in config.ADMINS) or (level == "owner" and uid != config.OWNER_ID):
                return err("forbidden", 403)
            tgu["full_name"] = " ".join(x for x in (tgu.get("first_name"), tgu.get("last_name")) if x) or "—"
            await db.upsert_user(uid, tgu.get("username"), tgu["full_name"])
            request["tg"] = tgu
            u = await db.get_user(uid)
            if u['banned'] and uid != config.OWNER_ID: return err('banned',403)
            if request.path not in ('/api/me','/api/profile','/api/lang') and uid != config.OWNER_ID:
                if await db.get_setting('maintenance','0') == '1': return err('maintenance',503)
                if not (u['profile_name'] and u['gender'] and u['age']): return err('profile_required',403)
            try: return await handler(request)
            except (ValueError, TypeError, KeyError, sqlite3.IntegrityError) as e:
                log.warning('Invalid request %s: %s',request.path,type(e).__name__)
                return err(str(e) if isinstance(e,ValueError) and str(e) in ('already_reviewed','insufficient_balance','room_full','bad_dates','room_not_found','duplicate_booking','duplicate_reservation') else 'bad_input')

        return wrapper
    return deco


async def body(request: web.Request) -> dict:
    try:
        data = await request.json()
        return data if isinstance(data, dict) else {}
    except Exception:  # noqa: BLE001
        return {}


bot_of = lambda r: r.app["bot"]  # noqa: E731


@web.middleware
async def cors(request: web.Request, handler):
    try:
        resp = web.Response(status=204) if request.method == "OPTIONS" else await handler(request)
    except web.HTTPException as e:
        resp=err('http_error',e.status)
    except Exception:
        log.exception('Server error at %s',request.path)
        resp=err('server_error',500)
    resp.headers["Access-Control-Allow-Origin"] = config.ALLOWED_ORIGIN
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Vary"] = "Origin"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    if request.path.startswith("/api/"): resp.headers["Cache-Control"] = "no-store"
    return resp


async def health(_: web.Request):
    return web.json_response({"ok": True})


# ------------------------------------------------------------ foydalanuvchi
@guard()
async def me(request):
    uid = request["tg"]["id"]
    u = await db.get_user(uid)
    refs = await db.ref_count(uid)
    return web.json_response({
        "admin": uid in config.ADMINS, "owner": uid == config.OWNER_ID, "lang": u["lang"], "theme": await setting_json("theme", DEFAULT_THEME), "name": u["profile_name"] or u["full_name"],
        "phone": bool(u["phone"]), "profile": bool(u['profile_name'] and u['gender'] and u['age']), "profile_name":u['profile_name'], "gender":u['gender'], "age":u['age'], "public_id":u['public_id'], "balance":u['balance'],
        "maintenance":uid!=config.OWNER_ID and await db.get_setting('maintenance','0')=='1', "version":await db.get_setting('version','0'), "first_price": not u["bonus_used"], "refs": refs,
        "disc": min(refs * config.REF_DISCOUNT_PER_FRIEND, config.MAX_REF_DISCOUNT),
        "banner": await db.get_setting("banner", ""), "link": f"https://t.me/{config.BOT_USERNAME}?start=ref{uid}",
        "ai": bool(config.GEMINI_API_KEY) and await db.get_setting("ai_enabled", "1") == "1",
        "tts": bool(config.ELEVEN_API_KEY), "tel": config.CLINIC_PHONE, "map": config.MAP_URL, "bot": config.BOT_USERNAME,
    })


@guard()
async def set_lang(request):
    lang = (await body(request)).get("lang")
    if lang in LANGUAGES:
        await db.update_user(request["tg"]["id"], lang=lang)
    else: return err("bad_lang")
    return web.json_response({"ok": True})


@guard()
async def media_list(_):
    return web.json_response([{"id": m["id"], "section": m["section"], "title": m["title"], "kind": m["kind"],
                               "url": f"/media/{m['file']}"} for m in await db.list_media()])


@guard()
async def book(request):
    d, tgu = await body(request), request["tg"]
    wanted = str(d.get("time") or "").strip()[:100]
    ok, res = await actions.create_booking(bot_of(request), tgu["id"], str((await db.get_user(tgu["id"]))["profile_name"]),
                                           d.get("doctor"), d.get("stage"), wanted, d.get("prepay") is True)
    if not ok:
        return err(res)
    lang = res["lang"]
    note = (tr(lang, "b_note_bonus") if res["used_bonus"] else "") + (tr(lang, "b_note_ref", disc=res["refs"]) if res["refs"] else "")
    await sv.safe_send(bot_of(request), tgu["id"], tr(lang, "b_done", id=res["id"], time=html.escape(wanted),
                       doctor=res["doctor"], price=config.fmt_price(res["price"]), note=note))
    return web.json_response({"id": res["id"], "price": res["price"], "used_bonus": res["used_bonus"]})


@guard()
async def callback(request):
    uid = request["tg"]["id"]
    status, _ = await actions.create_callback_request(bot_of(request), uid)
    if status == "ok":
        u = await db.get_user(uid)
        await sv.safe_send(bot_of(request), uid, tr(u["lang"] or "uz", "c_ok", phone_user=u["phone"]))
    return web.json_response({"status": status})


@guard()
async def support(request):
    text, tgu = str((await body(request)).get("text") or "").strip(), request["tg"]
    if not text or len(text)>3000:
        return err("empty")
    ok = await actions.send_support(bot_of(request), tgu["id"], tgu["full_name"], tgu.get("username"), text)
    return web.json_response({"ok": ok})


@guard()
async def ai(request):
    tgu, text = request["tg"], str((await body(request)).get("text") or "").strip()[:1000]
    uid = tgu["id"]
    if not text:
        return err("empty")
    if not config.GEMINI_API_KEY or await db.get_setting("ai_enabled", "1") != "1":
        return err("ai_off", 503)
    if not sv.AI_LIMIT.allow(uid):
        return err("limit", 429)
    # AI is for clinic information. No medical history or identifiers should be sent.
    if d_sensitive(text): return err('private_info')
    if not (await db.get_user(uid))['profile_name']: return err('profile_required',403)
    qid = await db.add_question(uid, text)
    hist = WEB_HISTORY.setdefault(uid, [])
    try:
        answer = await sv.ask_gemini(hist[-8:], text, LANGUAGES.get((await db.get_user(uid))["lang"], "Uzbek Latin"))
    except Exception as e:  # noqa: BLE001
        log.error("Gemini xatosi (mini ilova): %s", e)
        await sv.notify_owner(bot_of(request), "Gemini xatosi (mini ilova)", str(e))
        return err("ai_error", 502, detail="")
    hist.extend([{"role": "user", "parts": [{"text": text}]}, {"role": "model", "parts": [{"text": answer}]}])
    WEB_HISTORY[uid] = hist[-10:]
    await db.update_question(qid, answer=answer)
    return web.json_response({"answer": answer, "qid": qid})


@guard()
async def tts(request):
    uid = request["tg"]["id"]
    try:
        q = await db.get_question(int(str((await body(request)).get("qid"))))
    except ValueError:
        return err("bad_input")
    if not q or q["tg_id"] != uid or not q["answer"] or not config.ELEVEN_API_KEY:
        return err("not_found", 404)
    path = os.path.join(TTS_DIR, f"{q['id']}.mp3")
    if not os.path.exists(path):  # bir marta yaratib, keyin diskdan beramiz (qayta pul to'lamaymiz)
        if not sv.TTS_LIMIT.allow(uid):
            return err("limit", 429)
        try:
            audio = await sv.eleven_tts(sv.clean_for_tts(q["answer"]))
        except Exception as e:  # noqa: BLE001
            log.error("ElevenLabs xatosi (mini ilova): %s", e)
            await sv.notify_owner(bot_of(request), "ElevenLabs xatosi (mini ilova)", str(e))
            return err("tts_error", 502, detail="")
        with open(path, "wb") as f:
            f.write(audio)
    return web.FileResponse(path, headers={"Content-Type": "audio/mpeg"})


# ------------------------------------------------------------ admin
@guard("admin")
async def overview(_):
    return web.json_response({**await db.stats(), "ai": await db.get_setting("ai_enabled", "1") == "1"})


@guard("admin")
async def appointments(request):
    status = request.query.get("status") or None
    out = []
    for a in await db.list_appointments(status=status, limit=min(int(request.query.get("limit", "60") or 60), 200)):
        u = await db.get_user(a["tg_id"]) or {}
        out.append({
            "id": a["id"], "name": a["name"], "phone": a["phone"], "username": u.get("username"),
            "doctor": config.DOCTORS.get(a["doctor"], {}).get("name", "Farqi yo'q"), "doctor_key": a["doctor"],
            "stage": sv.STAGE_UZ.get(a["stage"], a["stage"]), "time": a["wanted_time"], "st": a["status"],
            "status": sv.STATUS_UZ.get(a["status"], a["status"]), "price": a["price"], "prepaid":a["prepaid"],
            "created": sv.to_local_str(a["created_at"]),
        })
    return web.json_response(out)


@guard("admin")
async def app_action(request):
    d, tgu = await body(request), request["tg"]
    try:
        aid = int(d.get("id"))
    except (TypeError, ValueError):
        return err("bad_input")
    act, val, bot = d.get("action"), str(d.get("value") or "").strip(), bot_of(request)
    who = tgu["full_name"]
    if act == "ok":
        ok, msg = await actions.accept(bot, aid, who)
    elif act == "no":
        ok, msg = await actions.reject(bot, aid, val[:300] or None, who)
    elif act == "time" and val:
        if not sv.parse_dt(val) or sv.parse_dt(val)<=sv.datetime.now(sv.timezone.utc): return err("bad_time")
        ok, msg = await actions.change_time(bot, aid, val, who)
    elif act == "doctor" and val in DOCTOR_KEYS:
        ok, msg = await actions.change_doctor(bot, aid, val, who)
    elif act == "reply" and val:
        ok, msg = await actions.reply_patient(bot, aid, val)
    else:
        return err("bad_input")
    return web.json_response({"ok": ok, "msg": msg})


@guard("admin")
async def callbacks(_):
    return web.json_response([{
        "id": x["id"], "name": x["name"], "phone": x["phone"], "done": x["status"] != "new",
        "created": sv.to_local_str(x["created_at"]), "by": x["handled_by"]} for x in await db.list_callbacks(limit=100)])


@guard("admin")
async def callback_done(request):
    try:
        await db.update_callback(int((await body(request)).get("id")), status="done", handled_by=request["tg"]["full_name"])
    except (TypeError, ValueError):
        return err("bad_input")
    return web.json_response({"ok": True})


@guard("owner")
async def questions(_):
    return web.json_response([{
        "id": q["id"], "name": q.get("full_name"), "username": q.get("username"), "phone": q.get("phone"),
        "question": q["question"], "answer": q["answer"], "created": sv.to_local_str(q["created_at"])}
        for q in await db.list_questions(limit=50)])


@guard("owner")
async def users(_):
    return web.json_response([{
        "id": u["tg_id"], "name": u["profile_name"] or u["full_name"], "username": u["username"], "phone": u["phone"],
        "lang": u["lang"], "created": sv.to_local_str(u["created_at"])} for u in await db.list_users(limit=100)])


@guard("owner")
async def broadcast(request):
    text = str((await body(request)).get("text") or "").strip()[:3500]
    if not text:
        return err("empty")
    asyncio.create_task(actions.broadcast_text(bot_of(request), request["tg"]["id"], text))
    return web.json_response({"ok": True, "users": len(await db.active_user_ids())})


@guard("owner")
async def ai_toggle(request):
    on = bool((await body(request)).get("on"))
    await db.set_setting("ai_enabled", "1" if on else "0")
    return web.json_response({"ai": on})


# ------------------------------------------------------------ owner
@guard("owner")
async def owner_media(_):
    return web.json_response([{"id": m["id"], "section": m["section"], "title": m["title"], "kind": m["kind"],
                               "status": m["status"], "url": f"/media/{m['file']}" if m["file"] else ""}
                              for m in await db.list_media(ready_only=False)])


@guard("owner")
async def owner_upload(request):
    reader = await request.multipart()
    section, title, tmp, kind = "gallery", "", None, None
    while True:
        part = await reader.next()
        if part is None:
            break
        if part.name == "section":
            section = (await part.text()).strip()
        elif part.name == "title":
            title = (await part.text()).strip()[:80]
        elif part.name == "file":
            kind = media_store.kind_of(part.filename or "")
            if not kind:
                return err("bad_type")
            try:
                tmp, _ = await media_store.save_upload(part, part.filename)
            except ValueError as e:
                return err(str(e), 413 if str(e)=="too_big" else 400)
            break
    if not tmp:
        return err("no_file")
    mid = await db.add_media(section if section in media_store.SECTIONS else "gallery", title, kind, "")
    await media_store.process(mid, tmp, kind)
    await publish()
    return web.json_response({"id": mid, "status": "ready"})


@guard("owner")
async def owner_media_delete(request):
    try:
        row = await db.get_media(int((await body(request)).get("id")))
    except (TypeError, ValueError):
        return err("bad_input")
    if row:
        current=await setting_json('theme',DEFAULT_THEME)
        if current.get('background')=='/media/'+row['file']:
            current['background']=''; await db.set_setting('theme',json.dumps(current))
        await media_store.remove_files(row)
        await db.delete_media(row["id"])
        await publish()
    return web.json_response({"ok": True})


@guard("owner")
async def owner_banner(request):
    await db.set_setting("banner", str((await body(request)).get("text") or "").strip()[:300])
    await publish()
    return web.json_response({"ok": True})


# ------------------------------------------------------------ ilova
def make_app(bot) -> web.Application:
    app = web.Application(middlewares=[cors],client_max_size=201*1024*1024)
    app["bot"] = bot
    os.makedirs(config.MEDIA_DIR, exist_ok=True)
    os.makedirs(TTS_DIR, exist_ok=True)
    g, p = web.get, web.post
    app.add_routes([
        g("/", health), g("/health", health),
        g("/api/me", me), p("/api/lang", set_lang), g("/api/media", media_list),
        p("/api/book", book), p("/api/callback", callback), p("/api/support", support),
        p("/api/ai", ai), p("/api/tts", tts),
        g("/api/admin/overview", overview), g("/api/admin/appointments", appointments), p("/api/admin/app", app_action),
        g("/api/admin/callbacks", callbacks), p("/api/admin/callback_done", callback_done),
        g("/api/admin/questions", questions), g("/api/admin/users", users),
        p("/api/admin/broadcast", broadcast), p("/api/admin/ai", ai_toggle),
        g("/api/owner/media", owner_media), p("/api/owner/media", owner_upload),
        p("/api/owner/media_delete", owner_media_delete), p("/api/owner/banner", owner_banner),
        web.route("OPTIONS", "/{tail:.*}", health),
    ])
    app.add_routes(EXTRA_ROUTES)
    app.router.add_static("/media", config.MEDIA_DIR)
    return app
# Additional WebApp-only features.
def d_sensitive(text):
    return bool(re.search(r'\b\d{7,}\b|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',text))

def uid(r): return r['tg']['id']
async def setting_json(key, default): return json.loads(await db.get_setting(key,json.dumps(default)))
async def publish(): await db.set_setting('version',str(time.time_ns()))
@guard()
async def profile(r):
    d=await body(r); name=str(d.get('name','')).strip(); gender=d.get('gender'); age=d.get('age'); phone=str(d.get('phone','')).strip().replace(' ','')
    if not 2<=len(name)<=80 or gender not in ('male','female','other','private') or type(age) is not int or not 1<=age<=120 or d.get('consent') is not True: return err('bad_profile')
    if phone and not re.fullmatch(r'\+[1-9]\d{7,14}',phone): return err('bad_phone')
    kw=dict(profile_name=name,gender=gender,age=age)
    if phone: kw['phone']=phone
    if uid(r)!=config.OWNER_ID and await db.get_setting('maintenance','0')=='1': return err('maintenance',503)
    await db.update_user(uid(r),**kw)
    return web.json_response({'ok':True})
@guard()
async def my_apps(r):
    return web.json_response(db.rows('SELECT id,doctor,wanted_time,status,price,prepaid FROM appointments WHERE tg_id=? ORDER BY id DESC LIMIT 100',(uid(r),)))
@guard()
async def confirm_time(r):
    d=await body(r); a=await db.get_appointment(int(d['id']))
    if not a or a['tg_id']!=uid(r) or a['status']!='time_changed': return err('not_found',404)
    if d.get('yes') is True:
        await db.update_appointment(a['id'],status='confirmed'); await sv.schedule_reminders(a['id'],a['scheduled_at'])
    else: await db.update_appointment(a['id'],status='new')
    await sv.refresh_app_messages(bot_of(r),a['id']); return web.json_response({'ok':True})
@guard()
async def support_history(r): return web.json_response(await db.support_list(uid(r)))
@guard('owner')
async def support_threads(r):
    return web.json_response(db.rows('SELECT s.tg_id,u.profile_name,u.public_id,max(s.id) last_id FROM support s JOIN users u USING(tg_id) GROUP BY s.tg_id ORDER BY last_id DESC LIMIT 200'))
@guard('owner')
async def support_thread(r): return web.json_response(await db.support_list(int(r.query['id'])))
@guard('owner')
async def support_reply(r):
    d=await body(r); target=int(d['id']); text=str(d['text']).strip()
    if not await db.get_user(target) or not 1<=len(text)<=3000: return err('bad_input')
    await db.support_add(target,'staff',text); await sv.safe_send(bot_of(r),target,'WebApp Support bo‘limida yangi javob bor.'); return web.json_response({'ok':True})
@guard()
async def content_list(r):
    lang=(await db.get_user(uid(r)))['lang']
    blocks=localized_blocks(await setting_json('blocks',DEFAULTS),DEFAULTS,lang)
    return web.json_response({'blocks':blocks,'news':await db.get_setting('news',''),'footer':await db.get_setting('footer',''),'badge':await db.get_setting('badge_url','')})
@guard('owner')
async def settings(r):
    return web.json_response({'blocks':await setting_json('blocks',DEFAULTS),'cards':await setting_json('cards',[]),'start_text':await db.get_setting('start_text','Humo Med klinikasiga xush kelibsiz!'),'start_video':await db.get_setting('start_video',config.MEDIA['intro_video']),'news':await db.get_setting('news',''),'footer':await db.get_setting('footer',''),'banner':await db.get_setting('banner',''),'badge_url':await db.get_setting('badge_url',''),'maintenance':await db.get_setting('maintenance','0')=='1'})
@guard('owner')
async def save_settings(r):
    d=await body(r); blocks=d.get('blocks'); cards=d.get('cards',[])
    if not isinstance(blocks,dict) or set(blocks)!=set(DEFAULTS): return err('bad_blocks')
    if any(not isinstance(v,list) or len(v)!=2 or any(not isinstance(x,str) or not x.strip() or len(x)>1500 for x in v) for v in blocks.values()): return err('bad_blocks')
    if not isinstance(cards,list) or len(cards)>10 or any(not isinstance(c,dict) or not re.fullmatch(r'\d{16,19}',str(c.get('number',''))) or not 1<=len(str(c.get('label','')))<=80 for c in cards): return err('bad_cards')
    if type(d.get('maintenance')) is not bool: return err('bad_input')
    badge=str(d.get('badge_url',''))
    if badge and not re.fullmatch(r'/media/[a-f0-9]{32}\.(png|webp|webm|mp4|jpg)',badge): return err('bad_badge')
    start_video=str(d.get('start_video',''))
    if start_video.startswith('/') and (not re.fullmatch(r'/media/[a-f0-9]{32}\.mp4',start_video) or not os.path.isfile(os.path.join(config.MEDIA_DIR,os.path.basename(start_video)))): return err('bad_start_video')
    if start_video and not start_video.startswith('/') and not re.fullmatch(r'[A-Za-z0-9_-]{10,300}',start_video): return err('bad_start_video')
    data={k:str(d.get(k,''))[:(900 if k=='start_text' else 3000)] for k in ('start_text','start_video','news','footer','banner')}; data.update(blocks=json.dumps(blocks,ensure_ascii=False),cards=json.dumps(cards),badge_url=badge,maintenance='1' if d['maintenance'] else '0')
    db.C.execute('BEGIN IMMEDIATE')
    try:
        for k,v in data.items(): await db.set_setting(k,v)
        await publish(); db.C.commit()
    except BaseException: db.C.rollback(); raise
    return web.json_response({'ok':True})
@guard('owner')
async def maintenance(r):
    d=await body(r)
    if type(d.get('on')) is not bool: return err('bad_input')
    await db.set_setting('maintenance','1' if d['on'] else '0'); await publish(); return web.json_response({'ok':True})
AUDIO_LOCK=asyncio.Lock()
@guard()
async def content_audio(r):
    key=r.query.get('key'); blocks=localized_blocks(await setting_json('blocks',DEFAULTS),DEFAULTS,(await db.get_user(uid(r)))['lang'])
    if key not in blocks: return err('not_found',404)
    text=sv.clean_for_tts(blocks[key][1],1500)
    fingerprint=hashlib.sha256((config.ELEVEN_MODEL+'|'+config.ELEVEN_VOICE_ID+'|'+text).encode()).hexdigest()
    path=os.path.join(TTS_DIR,'static-'+fingerprint+'.mp3')
    async with AUDIO_LOCK:
        if not os.path.exists(path):
            if uid(r)!=config.OWNER_ID: return err('audio_not_prepared',404)
            if not config.ELEVEN_API_KEY: return err('tts_off',503)
            audio=await sv.eleven_tts(text); tmp=path+'.tmp'
            with open(tmp,'wb') as f: f.write(audio)
            os.replace(tmp,path)
    return web.FileResponse(path,headers={'Content-Type':'audio/mpeg'})
@guard()
async def wallet(r):
    u=await db.get_user(uid(r)); return web.json_response({'id':u['public_id'],'balance':u['balance'],'cards':await setting_json('cards',[]),'payments':db.rows('SELECT id,amount,method,status,created_at FROM payments WHERE tg_id=? ORDER BY id DESC LIMIT 100',(uid(r),)),'ledger':db.rows('SELECT delta,reason,created_at FROM ledger WHERE tg_id=? ORDER BY id DESC LIMIT 100',(uid(r),))})
@guard()
async def topup(r):
    d=await body(r); amount=d.get('amount'); ref=str(d.get('reference','')).strip(); method=d.get('method')
    if type(amount) is not int or not 1000<=amount<=10000000 or not re.fullmatch(r'[A-Za-z0-9_-]{5,100}',ref) or method not in ('card','click','payme'): return err('bad_payment')
    # A request is not a payment. Only verified bank transfers are credited.
    pid=await db.payment_request(uid(r),amount,method,ref.lower()); return web.json_response({'id':pid,'status':'pending'})
@guard('owner')
async def payments(r): return web.json_response(db.rows('SELECT p.*,u.public_id FROM payments p JOIN users u USING(tg_id) ORDER BY p.id DESC LIMIT 200'))
@guard('owner')
async def review_payment(r):
    d=await body(r)
    if type(d.get('approve')) is not bool or (d['approve'] and d.get('verified') is not True): return err('verification_required')
    await db.payment_review(int(d['id']),uid(r),d['approve']); return web.json_response({'ok':True})
@guard()
async def rooms(r): return web.json_response(db.rows('SELECT * FROM rooms WHERE active=1'))
@guard()
async def reserve_room(r):
    d=await body(r); rid=await db.reserve(uid(r),int(d['room']),str(d['start']),str(d['end'])); return web.json_response({'id':rid,'status':'pending'})
@guard()
async def my_rooms(r): return web.json_response(db.rows('SELECT b.*,r.name FROM reservations b JOIN rooms r ON r.id=b.room_id WHERE b.tg_id=? ORDER BY b.id DESC',(uid(r),)))
@guard('admin')
async def admin_rooms(r): return web.json_response({'rooms':db.rows('SELECT * FROM rooms'),'reservations':db.rows('SELECT b.*,r.name,u.profile_name,u.public_id FROM reservations b JOIN rooms r ON r.id=b.room_id JOIN users u USING(tg_id) ORDER BY b.id DESC LIMIT 200')})
@guard('admin')
async def add_room(r):
    d=await body(r); name=str(d['name']).strip(); kind=d['kind']; capacity=d['capacity']
    if not 1<=len(name)<=80 or kind not in ('normal','lux') or type(capacity) is not int or not 1<=capacity<=4: return err('bad_input')
    return web.json_response({'id':db.insert('rooms',name=name,kind=kind,capacity=capacity)})
@guard('admin')
async def room_action(r):
    d=await body(r); status=d['status']
    if status not in ('confirmed','rejected'): return err('bad_input')
    cur=db.C.execute("UPDATE reservations SET status=? WHERE id=? AND status='pending'",(status,int(d['id'])))
    if not cur.rowcount: return err('already_reviewed')
    return web.json_response({'ok':True})
EXTRA_ROUTES=[web.post('/api/profile',profile),web.get('/api/my/appointments',my_apps),web.post('/api/my/confirm',confirm_time),web.get('/api/support',support_history),web.get('/api/owner/support',support_threads),web.get('/api/owner/thread',support_thread),web.post('/api/owner/reply',support_reply),web.get('/api/content',content_list),web.get('/api/owner/settings',settings),web.post('/api/owner/settings',save_settings),web.post('/api/owner/maintenance',maintenance),web.get('/api/content/audio',content_audio),web.get('/api/wallet',wallet),web.post('/api/wallet/topup',topup),web.get('/api/owner/payments',payments),web.post('/api/owner/payment',review_payment),web.get('/api/rooms',rooms),web.post('/api/rooms/reserve',reserve_room),web.get('/api/my/rooms',my_rooms),web.get('/api/admin/rooms',admin_rooms),web.post('/api/admin/rooms',add_room),web.post('/api/admin/rooms/action',room_action)]

@guard('owner')
async def emoji(r):
    bot=bot_of(r)
    stickers=await bot.get_custom_emoji_stickers(custom_emoji_ids=['5350722806281676158'])
    if not stickers: return err('emoji_not_found',404)
    st=stickers[0]
    if st.is_animated: return web.json_response({'message':'Bu TGS (Lottie) emoji. PNG yoki WebM ko‘rinishida Media bo‘limiga yuklang; TGS konvertori kiritilmagan.'})
    ext='.webm' if st.is_video else '.webp'; filename=uuid.uuid4().hex+ext
    data=io.BytesIO(); await bot.download(st,destination=data)
    if not data.getbuffer().nbytes or data.getbuffer().nbytes>5*1024*1024: return err('bad_emoji')
    with open(os.path.join(config.MEDIA_DIR,filename),'xb') as f: f.write(data.getvalue())
    mid=await db.add_media('badge','Telegram custom emoji 5350722806281676158','video' if st.is_video else 'image',filename)
    db.run("UPDATE media SET status='ready' WHERE id=?",(mid,))
    return web.json_response({'url':'/media/'+filename})
EXTRA_ROUTES.append(web.post('/api/owner/emoji',emoji))

@guard('owner')
async def get_theme(r):
    return web.json_response({'theme':await setting_json('theme',DEFAULT_THEME),'defaults':DEFAULT_THEME,'images':[{'url':'/media/'+m['file'],'title':m['title']} for m in await db.list_media() if m['kind']=='image']})
@guard('owner')
async def save_theme(r):
    d=await body(r)
    try: value=validate_theme(d)
    except ValueError: return err('bad_theme')
    db.C.execute('BEGIN IMMEDIATE')
    try:
        await db.set_setting('theme',json.dumps(value)); await publish(); db.C.commit()
    except BaseException: db.C.rollback(); raise
    return web.json_response({'ok':True})
EXTRA_ROUTES.extend([web.get('/api/owner/theme',get_theme),web.post('/api/owner/theme',save_theme)])
