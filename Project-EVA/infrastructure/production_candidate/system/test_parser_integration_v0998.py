import unittest,tempfile,sys,json
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from sqlalchemy import select
from jobs.job_queue import jobs
class ParserIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path,automation=True,start_worker=False,parser_mode="process")
        self.c=self.enterContext(TestClient(self.app))
        self.h={"Authorization":"Bearer "+self.c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    def req(self,m,url,b=None,code=200):
        r=self.c.request(m,url,json=b,headers=self.h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def create(self):
        return self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":"note.txt","text":"知识管理 EVA"},201)["id"]
    def test_explicit_process(self):
        k=self.create();r=self.req("POST",f"/documents/{k}/extraction")
        self.assertEqual(r["state"],"READY");self.assertIn("知识管理",r["text"])
    def test_automatic_process(self):
        k=self.create()
        for _ in range(10):
            if work_once(self.app) is None:break
        r=self.req("POST","/search",{"library_id":self.lib,"query":"body:知识管理"})
        self.assertEqual([d["id"] for d in r["results"]],[k])
    def test_timeout_no_inline_fallback(self):
        self.app.state.parser_timeout=.001;k=self.create()
        r=self.req("POST",f"/documents/{k}/extraction")
        self.assertEqual((r["state"],r["text"]),("FAILED",""))
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.assertEqual(self.req("GET",f"/documents/{k}/extraction")["state"],"FAILED")
    def test_malformed_pdf(self):
        from automation import actor_scope
        with actor_scope(self.u):k=self.app.state.repo.create(self.lib,self.a,"bad.pdf",b"%PDF-1.7 malformed")
        self.assertEqual(self.req("POST",f"/documents/{k}/extraction")["state"],"FAILED")
        self.assertEqual(self.req("GET",f"/documents/{k}/organization")["tags"],[])
    def test_configuration(self):
        with self.assertRaises(ValueError):make_app(self.path,parser_mode="invalid")

    def test_failed_parser_blocks_event_approval(self):
        rule=self.req("POST",f"/libraries/{self.lib}/rules",{"name":"safe","query":"name:note","action":{"kind":"add_tag","value":"reviewed"}},201)["id"]
        url=f"/system/rules/{rule}/event-subscriptions"
        self.req("POST",url,{"request_id":"a"*32,"expected_revision":0,"duration_minutes":60})
        self.app.state.parser_timeout=.001
        key=self.create()
        for _ in range(10):
            if work_once(self.app) is None:break
        self.assertEqual(self.req("GET",url)["results"][0]["outcome"],"BODY_UNAVAILABLE")
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],[])
