import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class Links(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login()
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n="owner",pw="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":n,"password":pw});self.assertEqual(r.status_code,200)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,body=None,code=200,h=None):
        r=self.c.request(m,url,json=body,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def create(self,text,name="note.md"):
        k=self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":name,"text":text},201)["id"]
        self.req("POST",f"/documents/{k}/extraction");return k
    def links(self,k):return self.req("GET",f"/system/documents/{k}/links")
    def dup(self):return self.req("GET",f"/system/libraries/{self.lib}/duplicates")["groups"]
    def test_links_and_backlinks(self):
        k=self.create("eva://document/"+self.d+" eva://document/"+self.d)
        self.assertEqual([x["id"] for x in self.links(k)["outgoing"]],[self.d])
        self.assertEqual([x["id"] for x in self.links(self.d)["incoming"]],[k])
        self.req("PUT",f"/documents/{self.d}/name",{"name":"renamed.md"})
        self.assertEqual(self.links(k)["outgoing"][0]["name"],"renamed.md")
    def test_stale_and_restore(self):
        k=self.create("eva://document/"+self.d)
        self.req("PUT",f"/documents/{k}/content",{"text":"changed","expected_revision":0})
        self.assertFalse(self.links(k)["source_ready"]);self.assertEqual(self.links(self.d)["incoming"],[])
        self.req("POST",f"/system/documents/{k}/versions/0/restore",{"expected_revision":1})
        self.req("POST",f"/documents/{k}/extraction")
        self.assertEqual(self.links(self.d)["incoming"][0]["id"],k)
    def test_cross_library_and_permissions(self):
        other=self.app.state.repo.library("private");g=self.app.state.repo.group(other,"secret")
        secret=self.app.state.repo.create(other,g,"secret.md",b"private")
        k=self.create("eva://document/"+secret)
        r=self.links(k);self.assertEqual(r["outgoing"],[]);self.assertEqual(r["unresolved_count"],1)
        self.req("GET",f"/system/documents/{secret}/links",code=404)
        self.req("GET",f"/system/libraries/{other}/duplicates",code=404)
        self.req("GET",f"/system/documents/{k}/links",code=401,h={})
    def test_trashed_target(self):
        k=self.create("target");a=self.create("eva://document/"+k)
        self.req("DELETE",f"/documents/{k}/placements/{self.a}")
        self.assertEqual(self.links(a)["outgoing"],[])
        self.req("POST",f"/documents/{k}/restore",{"group_id":self.a})
        self.assertEqual(self.links(a)["outgoing"][0]["id"],k)
    def test_duplicate_vs_replicate(self):
        k=self.create("same")
        self.req("POST",f"/documents/{k}/replicate",{"group_id":self.b})
        self.assertEqual(self.dup(),[])
        other=self.req("POST",f"/documents/{k}/duplicate",{"group_id":self.b},201)["id"]
        self.assertEqual({x["id"] for x in self.dup()[0]["documents"]},{k,other})
        self.req("PUT",f"/documents/{other}/content",{"text":"different","expected_revision":0})
        self.assertEqual(self.dup(),[])
    def test_duplicate_cross_library(self):
        k=self.create("same");other=self.app.state.repo.library("private");g=self.app.state.repo.group(other,"secret")
        self.app.state.repo.create(other,g,"secret.md",b"same")
        self.assertEqual(self.dup(),[])
