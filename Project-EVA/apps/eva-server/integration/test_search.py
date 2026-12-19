import unittest,tempfile
from fastapi.testclient import TestClient
from server import initialize,build
from search_engine import parse,evaluate
class Query(unittest.TestCase):
    def test_precedence(self):
        f={"name":["alpha"],"body":["中文知识"],"tag":[],"comment":[]}
        self.assertTrue(evaluate(parse("alpha OR beta AND gamma"),f)[0])
        self.assertFalse(evaluate(parse("(alpha OR beta) AND gamma"),f)[0])
        self.assertTrue(evaluate(parse('name:alpha body:"中文知识"'),f)[0])
    def test_unknown(self):
        f={"name":["alpha"],"body":None,"tag":[],"comment":[]}
        self.assertIsNone(evaluate(parse("NOT body:secret"),f)[0])
        self.assertTrue(evaluate(parse("name:alpha OR body:secret"),f)[0])
        self.assertFalse(evaluate(parse("name:beta AND body:secret"),f)[0])
    def test_normalization(self):
        self.assertTrue(evaluate(parse("name:ＡＢＣ"),{"name":["abc"]})[0])
    def test_invalid(self):
        for s in ["","a OR","(a","a)","foo:x","name:","a AND AND b",'"unclosed',"NOT "*25+"x"]:
            with self.subTest(s=s),self.assertRaises(ValueError):parse(s)
class API(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.u,self.lib,self.a,self.b,self.d=initialize(self.tmp.name,"owner","synthetic-password-123")
        self.c=TestClient(build(self.tmp.name));self.c.__enter__()
        self.h=self.login("owner","synthetic-password-123")
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,name,pw):
        r=self.c.post("/auth/login",json={"username":name,"password":pw})
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,path,body=None,h=None):return self.c.request(m,path,json=body,headers=h or self.h)
    def search(self,q,h=None):
        r=self.req("POST","/search",{"query":q,"library_id":self.lib},h)
        self.assertEqual(r.status_code,200,r.text);return r.json()
    def index(self):self.assertEqual(self.req("POST",f"/documents/{self.d}/extraction").status_code,200)
    def test_chinese(self):
        self.index();self.assertEqual(self.search("body:本地集成")["total"],1)
    def test_missing_and_negation(self):
        r=self.search("NOT body:absent");self.assertEqual(r["total"],0);self.assertEqual(r["body_unavailable"],1)
        self.index();self.assertEqual(self.search("NOT body:absent")["total"],1)
    def test_edit_invalidation(self):
        self.index();self.req("PUT",f"/documents/{self.d}/content",{"text":"replacement","expected_revision":0})
        self.assertEqual(self.search("body:本地")["total"],0);self.index()
        self.assertEqual(self.search("body:replacement")["total"],1)
    def test_rename_invalidation(self):
        self.index();self.req("PUT",f"/documents/{self.d}/name",{"name":"renamed.bin"})
        self.assertEqual(self.search("body:本地")["total"],0)
        self.assertEqual(self.search("name:renamed")["total"],1)
    def test_trash_restore(self):
        self.index();self.req("DELETE",f"/documents/{self.d}/placements/{self.b}")
        self.assertEqual(self.search("body:本地")["total"],0)
        self.req("POST",f"/documents/{self.d}/restore",{"group_id":self.a})
        self.assertEqual(self.search("body:本地")["total"],1)
    def test_metadata_live(self):
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["研究"]})
        self.req("PUT",f"/documents/{self.d}/properties",{"comment":"计划","rating":3})
        self.assertEqual(self.search("tag:研究 AND comment:计划")["total"],1)
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":[]})
        self.assertEqual(self.search("tag:研究")["total"],0)
    def test_permission(self):
        s=self.c.app.state.sec;u=s.add_user("reader","synthetic-reader-123")
        h=self.login("reader","synthetic-reader-123")
        body={"query":"name:EVA","library_id":self.lib}
        self.assertEqual(self.c.post("/search",json=body).status_code,401)
        self.assertEqual(self.req("POST","/search",body,h).status_code,404)
        s.grant(u,self.lib,"reader");self.assertEqual(self.search("name:EVA",h)["total"],1)
        s.revoke_grant(u,self.lib);self.assertEqual(self.req("POST","/search",body,h).status_code,404)
    def test_dedup_and_rank(self):
        self.index();self.req("POST",f"/documents/{self.d}/replicate",{"group_id":self.a})
        r=self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":"Other.md","text":"EVA"})
        k=r.json()["id"];self.req("POST",f"/documents/{k}/extraction")
        x=self.search("EVA");self.assertEqual(x["total"],2);self.assertEqual(x["results"][0]["id"],self.d)
    def test_invalid_api(self):
        self.assertEqual(self.req("POST","/search",{"library_id":self.lib,"query":"x OR"}).status_code,400)
