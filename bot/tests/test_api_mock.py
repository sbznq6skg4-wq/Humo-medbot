"""API authentication/role checks with fake Telegram/AI dependencies, no network."""
import sys, types, os, tempfile, time, json, hmac, hashlib, unittest
from pathlib import Path
from urllib.parse import urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config, db
from aiohttp.test_utils import TestClient, TestServer
class APITest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp=tempfile.TemporaryDirectory(); config.DB_PATH=os.path.join(self.tmp.name,'db.sqlite'); config.MEDIA_DIR=os.path.join(self.tmp.name,'media'); config.BOT_TOKEN='test-token'
        self.original={k:sys.modules.get(k) for k in ('actions','services','api')}
        sys.modules['actions']=types.ModuleType('actions'); sys.modules['services']=types.ModuleType('services'); sys.modules.pop('api',None)
        import api
        api.TTS_DIR=os.path.join(self.tmp.name,'tts'); await db.init(); self.client=TestClient(TestServer(api.make_app(object()))); await self.client.start_server()
    async def asyncTearDown(self):
        await self.client.close(); await db.close(); self.tmp.cleanup()
        for k,v in self.original.items():
            if v is None: sys.modules.pop(k,None)
            else: sys.modules[k]=v
    def auth(self,uid,age=0):
        data={'auth_date':str(int(time.time())+age),'user':json.dumps({'id':uid,'first_name':'Test'})}; check='\n'.join(f'{k}={v}' for k,v in sorted(data.items())); key=hmac.new(b'WebAppData',config.BOT_TOKEN.encode(),hashlib.sha256).digest(); data['hash']=hmac.new(key,check.encode(),hashlib.sha256).hexdigest(); return {'Authorization':'tma '+urlencode(data)}
    async def test_gate_roles_and_maintenance(self):
        c=self.client; user=self.auth(123); owner=self.auth(config.OWNER_ID); admin=self.auth(8046672592)
        self.assertEqual((await c.get('/api/me')).status,401)
        self.assertEqual((await c.get('/api/me',headers=self.auth(123,3600))).status,401)
        self.assertEqual((await c.get('/api/wallet',headers=user)).status,403)
        self.assertEqual((await c.post('/api/profile',headers=user,json={'name':'Test','gender':'private','age':20,'consent':True})).status,200)
        self.assertEqual((await c.get('/api/wallet',headers=user)).status,200)
        self.assertEqual((await c.get('/api/owner/settings',headers=user)).status,403)
        self.assertEqual((await c.get('/api/owner/settings',headers=admin)).status,403)
        self.assertEqual((await c.get('/api/owner/settings',headers=owner)).status,200)
        self.assertEqual((await c.post('/api/owner/maintenance',headers=owner,json={'on':True})).status,200)
        self.assertEqual((await c.get('/api/wallet',headers=user)).status,503)
        r=await c.get('/api/me',headers=user); self.assertTrue((await r.json())['maintenance'])
        self.assertEqual((await c.post('/api/owner/maintenance',headers=owner,json={'on':False})).status,200)
        self.assertEqual((await c.get('/api/wallet',headers=user)).status,200)
    async def test_language_and_design_permissions(self):
        from localization import LANGUAGES
        c=self.client; user=self.auth(123); owner=self.auth(config.OWNER_ID); admin=self.auth(8046672592)
        for lang in LANGUAGES:
            self.assertEqual((await c.post('/api/lang',headers=user,json={'lang':lang})).status,200)
            self.assertEqual((await (await c.get('/api/me',headers=user)).json())['lang'],lang)
        self.assertEqual((await c.post('/api/lang',headers=user,json={'lang':'invalid'})).status,400)
        for identity in (user,admin):
            self.assertEqual((await c.get('/api/owner/theme',headers=identity)).status,403)
            self.assertEqual((await c.post('/api/owner/theme',headers=identity,json={})).status,403)
            data=await (await c.get('/api/me',headers=identity)).json(); self.assertFalse(data['owner'])
        self.assertFalse((await (await c.get('/api/me',headers=user)).json())['admin'])
        self.assertTrue((await (await c.get('/api/me',headers=admin)).json())['admin'])
        data=await (await c.get('/api/owner/theme',headers=owner)).json(); theme=data['theme']; theme['accent']='#123456'; theme['radius']=30
        previous=(await (await c.get('/api/me',headers=user)).json())['version']
        self.assertEqual((await c.post('/api/owner/theme',headers=owner,json=theme)).status,200)
        data=await (await c.get('/api/me',headers=user)).json(); self.assertEqual(data['theme']['accent'],'#123456');self.assertNotEqual(data['version'],previous)
        theme['background']='https://example.com/a.png';self.assertEqual((await c.post('/api/owner/theme',headers=owner,json=theme)).status,400)
        theme['background']='';theme['accent']='red;display:none';self.assertEqual((await c.post('/api/owner/theme',headers=owner,json=theme)).status,400)
if __name__=='__main__': unittest.main()
