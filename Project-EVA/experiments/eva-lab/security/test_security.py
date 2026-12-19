import sys, unittest, tempfile
from pathlib import Path
from hashlib import sha256
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/"persistence"),str(base/"transfer")]
from sqlalchemy import create_engine,select
from fastapi.testclient import TestClient
from repository import Repository,configure
from storage import LocalStorage
from engine import Transfer
from security import Security,users,tokens,audit
from secure_api import create_app
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); r=Path(cls.tmp.name)
        cls.e=create_engine("sqlite:///"+str(r/"db.sqlite")); configure(cls.e)
        cls.r=Repository(cls.e,LocalStorage(r/"cas")); cls.t=Transfer(cls.r,r/"staging")
        cls.time=[1000]; cls.s=Security(cls.e,clock=lambda:cls.time[0],ttl=60)
        cls.a=cls.s.add_user("alice","test-alice-password")
        cls.b=cls.s.add_user("bob","test-bob-password")
        cls.c=cls.s.add_user("carol","test-carol-password")
        cls.client=TestClient(create_app(cls.s,cls.r,cls.t))
        cls.headers={}
        for name in ["alice","bob","carol"]:
            res=cls.client.post("/auth/login",json={"username":name,"password":"test-"+name+"-password"})
            assert res.status_code==200,res.text
            cls.headers[name]={"Authorization":"Bearer "+res.json()["access_token"]}
    @classmethod
    def tearDownClass(cls):
        cls.client.close(); cls.e.dispose(); cls.tmp.cleanup()
    def setUp(self):
        self.l=self.r.library("Private"); self.l2=self.r.library("Other")
        self.g=self.r.group(self.l,"A"); self.g2=self.r.group(self.l,"B"); self.other=self.r.group(self.l2,"C")
        self.s.grant(self.a,self.l,"owner"); self.s.grant(self.b,self.l,"reader")
        self.s.grant(self.c,self.l2,"editor")
        self.d=self.r.create(self.l,self.g,"sample",b"secret synthetic data")
    def req(self,method,path,who="alice",**kw):
        return self.client.request(method,path,headers=self.headers[who],**kw)
    def upload(self,who="alice"):
        data=b"abcdef"
        x=self.req("POST","/uploads",who,json={"library_id":self.l,"group_id":self.g,"name":"file","size":6,"sha256":sha256(data).hexdigest(),"part_size":3})
        self.assertEqual(x.status_code,201,x.text); return x.json()["id"]
    def test_missing_token(self):
        self.assertEqual(self.client.get("/libraries").status_code,401)
    def test_forged_token(self):
        self.assertEqual(self.client.get("/libraries",headers={"Authorization":"Bearer fabricated"}).status_code,401)
    def test_wrong_password(self):
        self.assertEqual(self.client.post("/auth/login",json={"username":"alice","password":"wrong"}).status_code,401)
        self.assertEqual(self.client.post("/auth/login",json={"username":"unknown","password":"wrong"}).json(),{"detail":"invalid credentials"})
    def test_password_and_token_storage(self):
        with self.e.connect() as c:
            u=c.execute(select(users).where(users.c.id==self.a)).mappings().one()
            self.assertNotEqual(u["password_hash"],b"test-alice-password"); self.assertEqual(len(u["salt"]),16)
            raw=self.headers["alice"]["Authorization"][7:]
            self.assertIsNotNone(c.execute(select(tokens).where(tokens.c.digest==self.s.token_hash(raw))).first())
            self.assertIsNone(c.execute(select(tokens).where(tokens.c.digest==raw)).first())
    def test_expiration(self):
        self.time[0]=1060
        try:self.assertEqual(self.req("GET","/libraries").status_code,401)
        finally:self.time[0]=1000
    def test_logout(self):
        raw=self.s.login("alice","test-alice-password"); hd={"Authorization":"Bearer "+raw}
        self.assertEqual(self.client.post("/auth/logout",headers=hd).status_code,200)
        self.assertEqual(self.client.get("/libraries",headers=hd).status_code,401)
    def test_disabled(self):
        u=self.s.add_user("disabled","test-disabled-password"); raw=self.s.login("disabled","test-disabled-password")
        self.s.disable(u)
        self.assertEqual(self.client.get("/libraries",headers={"Authorization":"Bearer "+raw}).status_code,401)
    def test_library_visibility(self):
        ids={x["id"] for x in self.req("GET","/libraries","carol").json()}
        self.assertIn(self.l2,ids); self.assertNotIn(self.l,ids)
    def test_group_visibility(self):
        self.assertEqual(self.req("GET","/libraries/"+self.l+"/groups","carol").status_code,404)
        self.assertEqual(self.req("GET","/groups/"+self.g+"/documents","carol").status_code,404)
        self.assertEqual(self.req("GET","/groups/"+self.g+"/documents","bob").status_code,200)
    def test_read_permissions(self):
        self.assertEqual(self.req("GET","/documents/"+self.d,"bob").status_code,200)
        self.assertEqual(self.req("GET","/documents/"+self.d,"carol").status_code,404)
        self.assertEqual(self.req("GET","/documents/nonexistent","carol").status_code,404)
    def test_reader_edit_denied(self):
        self.assertEqual(self.req("PUT","/documents/"+self.d+"/content","bob",json={"text":"bad","expected_revision":0}).status_code,404)
        self.assertEqual(self.r.read(self.d),b"secret synthetic data")
    def test_reader_create_denied(self):
        self.assertEqual(self.req("POST","/documents","bob",json={"library_id":self.l,"group_id":self.g,"name":"x","text":"y"}).status_code,404)
    def test_create_group_mismatch(self):
        self.s.grant(self.a,self.l2,"editor")
        self.assertEqual(self.req("POST","/documents",json={"library_id":self.l,"group_id":self.other,"name":"x","text":"y"}).status_code,404)
    def test_replication_boundary(self):
        self.s.grant(self.a,self.l2,"editor")
        self.assertEqual(self.req("POST","/documents/"+self.d+"/replicate",json={"group_id":self.other}).status_code,404)
        self.assertEqual(self.req("POST","/documents/"+self.d+"/replicate",json={"group_id":self.g2}).status_code,200)
    def test_copy_two_sides(self):
        path="/documents/"+self.d+"/duplicate"
        self.assertEqual(self.req("POST",path,"carol",json={"group_id":self.other}).status_code,404)
        self.assertEqual(self.req("POST",path,json={"group_id":self.other}).status_code,404)
        self.s.grant(self.b,self.l2,"editor")
        x=self.req("POST",path,"bob",json={"group_id":self.other})
        self.assertEqual(x.status_code,201); self.assertNotEqual(x.json()["id"],self.d)
    def test_remove_restore_permissions(self):
        path="/documents/"+self.d
        self.assertEqual(self.req("DELETE",path+"/placements/"+self.g,"bob").status_code,404)
        self.assertEqual(self.req("DELETE",path+"/placements/"+self.g).status_code,200)
        self.assertEqual(self.req("POST",path+"/restore","bob",json={"group_id":self.g}).status_code,404)
        self.assertEqual(self.req("POST",path+"/restore",json={"group_id":self.g}).status_code,200)
    def test_revoked_grant(self):
        self.s.revoke_grant(self.b,self.l)
        self.assertEqual(self.req("GET","/documents/"+self.d,"bob").status_code,404)
    def test_upload_owner_isolation(self):
        sid=self.upload()
        self.s.grant(self.b,self.l,"editor")
        self.assertEqual(self.req("GET","/uploads/"+sid,"bob").status_code,404)
        self.assertEqual(self.req("POST","/uploads/"+sid+"/complete","bob").status_code,404)
        self.assertEqual(self.req("DELETE","/uploads/"+sid,"bob").status_code,404)
    def test_upload_revocation(self):
        sid=self.upload(); self.s.revoke_grant(self.a,self.l)
        self.assertEqual(self.req("PUT","/uploads/"+sid+"/parts/0",content=b"abc").status_code,404)
        self.assertEqual(self.req("POST","/uploads/"+sid+"/complete").status_code,404)
    def test_upload_flow(self):
        sid=self.upload(); path="/uploads/"+sid
        for n,data in enumerate([b"abc",b"def"]):
            hd={**self.headers["alice"],"X-Content-SHA256":sha256(data).hexdigest()}
            self.assertEqual(self.client.put(path+"/parts/"+str(n),headers=hd,content=data).status_code,200)
        x=self.req("POST",path+"/complete"); self.assertEqual(x.status_code,200)
        k=x.json()["document_id"]
        self.assertEqual(self.req("GET","/documents/"+k+"/content","bob").content,b"abcdef")
    def test_range_authorization(self):
        path="/documents/"+self.d+"/content"
        hd={**self.headers["bob"],"Range":"bytes=0-5"}
        x=self.client.get(path,headers=hd); self.assertEqual((x.status_code,x.content),(206,b"secret"))
        hd={**self.headers["carol"],"Range":"bytes=0-5"}
        self.assertEqual(self.client.get(path,headers=hd).status_code,404)
    def test_audit_no_credentials(self):
        self.req("GET","/documents/"+self.d,"carol")
        with self.e.connect() as c:
            rows=list(c.execute(select(audit).where(audit.c.actor==self.c,audit.c.target==self.d)).mappings())
        self.assertTrue(any(x["outcome"]=="denied" for x in rows))
        self.assertNotIn(self.headers["carol"]["Authorization"],str(rows))
    def test_revoked_download(self):
        self.s.revoke_grant(self.b,self.l)
        self.assertEqual(self.req("GET","/documents/"+self.d+"/content","bob").status_code,404)
    def test_login_no_cache(self):
        x=self.client.post("/auth/login",json={"username":"alice","password":"test-alice-password"})
        self.assertEqual(x.status_code,200)
        self.assertEqual(x.headers["cache-control"],"no-store")
    def test_openapi_auth_contract(self):
        spec=self.client.get("/openapi.json").json()
        self.assertEqual(spec["components"]["securitySchemes"]["BearerAuth"]["scheme"],"bearer")
        self.assertEqual(spec["paths"]["/documents/{k}"]["get"]["security"],[{"BearerAuth":[]}])
        self.assertNotIn("security",spec["paths"]["/auth/login"]["post"])
if __name__=="__main__": unittest.main()
