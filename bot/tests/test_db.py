import sys, os, tempfile, unittest, asyncio
from pathlib import Path
from datetime import datetime,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config, db
class DBTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp=tempfile.TemporaryDirectory(); config.DB_PATH=os.path.join(self.tmp.name,'test.db'); await db.init()
        for i in (11,22):
            await db.upsert_user(i,None,'Telegram name'); await db.update_user(i,profile_name='Test',gender='private',age=25,phone='+998901234567')
    async def asyncTearDown(self):
        await db.close(); self.tmp.cleanup()
    async def test_payment_once(self):
        p=await db.payment_request(11,100000,'card','card:abcde'); await db.payment_review(p,config.OWNER_ID,True)
        with self.assertRaises(ValueError): await db.payment_review(p,config.OWNER_ID,True)
        self.assertEqual((await db.get_user(11))['balance'],100000)
        self.assertEqual(len(db.rows('SELECT * FROM ledger')),1)
    async def test_prepaid_refund_and_bonus(self):
        p=await db.payment_request(11,200000,'card','card:abcde'); await db.payment_review(p,config.OWNER_ID,True)
        a,price,bonus,refs=await db.book_atomic(11,'Test',None,'unknown','future',None,True); self.assertEqual(price,50000)
        self.assertEqual((await db.get_user(11))['balance'],150000)
        await db.reject_atomic(a,'test')
        self.assertEqual((await db.get_user(11))['balance'],200000)
        self.assertFalse((await db.get_user(11))['bonus_used'])
        with self.assertRaises(ValueError): await db.reject_atomic(a,'test')
    async def test_insufficient_rolls_back(self):
        with self.assertRaises(ValueError): await db.book_atomic(11,'Test',None,'unknown','future',None,True)
        self.assertEqual(len(await db.list_appointments()),0); self.assertFalse((await db.get_user(11))['bonus_used'])
    async def test_room_capacity(self):
        rid=db.insert('rooms',name='Test',kind='normal',capacity=1); d=datetime.now(config.TZ).date()+timedelta(days=1); e=d+timedelta(days=2)
        await db.reserve(11,rid,str(d),str(e))
        with self.assertRaisesRegex(ValueError,'room_full'): await db.reserve(22,rid,str(d),str(e))
        await db.reserve(22,rid,str(e),str(e+timedelta(days=1)))
    async def test_profile_referral_and_support(self):
        await db.upsert_user(33,'x','Name',11); self.assertEqual(await db.ref_count(11),0); await db.update_user(33,profile_name='Test',gender='private',age=20)
        self.assertEqual(await db.ref_count(11),1); await db.support_add(11,'user','test'); self.assertEqual(len(await db.support_list(11)),1); self.assertEqual(await db.support_list(22),[])
        old=(await db.get_user(11))['public_id']; await db.upsert_user(11,'new','New'); self.assertEqual(old,(await db.get_user(11))['public_id'])
    async def test_monthly_stats(self):
        await db.book_atomic(11,'Test',None,'unknown','future',None); await db.book_atomic(11,'Test',None,'unknown','future',None)
        s=await db.stats(); self.assertEqual(s['apps_month'],2); self.assertEqual(s['patients_month'],1)
if __name__=='__main__': unittest.main()
