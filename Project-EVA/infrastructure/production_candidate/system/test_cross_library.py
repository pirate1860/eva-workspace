import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class CrossLibrary(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        path=Path(self.tmp.name)/"data";self.u,self.lib,self.a,self.b,self.d=init(path,"owner","synthetic-password-123")
        self.app=make_app(path);self.c=self.enterContext(TestClient(self.app))
        self.h=self.login("owner","synthetic-password-123")
        self.repo=self.app.state.repo;self.sec=self.app.state.sec
        self.lib2=self.repo.library("Second");self.g2=self.repo.group(self.lib2,"Second group")
        self.sec.grant(self.u,self.lib2,"owner")
    def login(self,user,pw):
        r=self.c.post("/auth/login",json={"username":user,"password":pw});r.raise_for_status()
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,path,body=None,code=200,h=None):
        r=self.c.request(m,path,json=body,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def search(self,libs,**kw):return self.req("POST","/system/search-libraries",{"library_ids":libs,"query":"name:research",**kw})
    def document(self,lib,g,name,text):
        return self.req("POST","/documents",{"library_id":lib,"group_id":g,"name":name,"text":text},201)["id"]
    def test_global_order_and_page(self):
        a=self.document(self.lib,self.a,"research B.txt","body")
        b=self.document(self.lib2,self.g2,"research A.txt","body")
        r=self.search([self.lib,self.lib2],limit=1)
        self.assertEqual(r["total"],2);self.assertEqual(r["results"][0]["id"],b)
        self.assertEqual(self.search([self.lib2,self.lib],limit=1,offset=1)["results"][0]["id"],a)
    def test_permission_isolation(self):
        u=self.sec.add_user("reader","synthetic-reader-123");self.sec.grant(u,self.lib,"reader")
        h=self.login("reader","synthetic-reader-123")
        self.req("POST","/system/search-libraries",{"library_ids":[self.lib,self.lib2],"query":"name:research"},404,h)
        self.req("POST","/system/search-libraries",{"library_ids":[self.lib],"query":"name:research"},200,h)
    def test_validation(self):
        self.req("POST","/system/search-libraries",{"library_ids":[self.lib,self.lib],"query":"name:research"},400)
        self.req("POST","/system/search-libraries",{"library_ids":[],"query":"name:research"},422)
        self.req("POST","/system/search-libraries",{"library_ids":[self.lib],"query":"AND"},400)
    def test_replicants_and_trash(self):
        k=self.document(self.lib,self.a,"research.txt","body")
        self.req("POST",f"/documents/{k}/replicate",{"group_id":self.b})
        self.assertEqual(self.search([self.lib])["total"],1)
        self.req("DELETE",f"/documents/{k}/placements/{self.a}")
        self.req("DELETE",f"/documents/{k}/placements/{self.b}")
        self.assertEqual(self.search([self.lib])["total"],0)
    def fixture(self):
        k=self.document(self.lib,self.a,"source.txt","database index query optimization")
        q=self.document(self.lib,self.b,"related.txt","database index query optimization")
        for d in (k,q):self.req("POST",f"/documents/{d}/extraction")
        return k
    def test_classify_additive_and_repeat(self):
        k=self.fixture();r=self.req("GET",f"/documents/{k}/intelligence")
        self.assertIn(self.b,[g["id"] for g in r["classifications"]])
        body={"group_id":self.b,"expected_revision":0}
        self.assertTrue(self.req("POST",f"/system/documents/{k}/classify",body)["created"])
        self.assertFalse(self.req("POST",f"/system/documents/{k}/classify",body)["created"])
        self.assertEqual({g["id"] for g in self.req("GET",f"/documents/{k}/details")["placements"]},{self.a,self.b})
        self.assertEqual(self.repo.read(k),b"database index query optimization")
    def test_classify_reject_stale_and_scope(self):
        k=self.fixture();url=f"/system/documents/{k}/classify"
        self.req("POST",url,{"group_id":self.g2,"expected_revision":0},404)
        self.req("POST",url,{"group_id":self.b,"expected_revision":1},409)
        empty=self.repo.group(self.lib,"empty")
        self.req("POST",url,{"group_id":empty,"expected_revision":0},409)
        u=self.sec.add_user("reader","synthetic-reader-123");self.sec.grant(u,self.lib,"reader")
        h=self.login("reader","synthetic-reader-123")
        self.req("POST",url,{"group_id":self.b,"expected_revision":0},404,h)
