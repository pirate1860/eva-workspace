import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from system_backup import save,recover
class Schedule(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login();self.now=1000000;self.app.state.queue.clock=lambda:self.now
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self):
        r=self.c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
        self.assertEqual(r.status_code,200,r.text);return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,body=None,code=200):
        r=self.c.request(m,url,json=body,headers=self.h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def rule(self):
        return self.req("POST",f"/libraries/{self.lib}/rules",{"name":"Composite","query":"name:EVA","action":[{"kind":"add_tag","value":"reviewed"},{"kind":"set_rating","value":"4"},{"kind":"move","source_group_id":self.b,"value":self.a}]},201)["id"]
    def plan(self,k):
        r=self.req("POST",f"/rules/{k}/preview");return {x:r[x] for x in ("run_id","preview_digest")}
    def schedule(self,k,p,delay=1000):
        return self.req("POST",f"/system/rules/{k}/schedule",{**p,"delay_ms":delay})["id"]
    def org(self):return self.req("GET",f"/documents/{self.d}/organization")
    def test_composite_manual(self):
        k=self.rule();p=self.plan(k)
        self.assertEqual(self.req("POST",f"/rules/{k}/execute",p)["changed"],1)
        self.assertEqual(self.org()["tags"],["reviewed"]);self.assertEqual(self.org()["rating"],4)
        self.assertEqual(self.req("GET",f"/groups/{self.a}/documents")[0]["id"],self.d)
    def test_delay_and_replay(self):
        k=self.rule();p=self.plan(k);j=self.schedule(k,p)
        self.assertEqual(self.schedule(k,p),j);self.assertIsNone(work_once(self.app))
        self.now+=1000;self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.assertEqual(self.org()["rating"],4)
        self.assertEqual(self.req("POST",f"/rules/{k}/execute",p)["changed"],1)
        self.assertEqual(self.req("GET",f"/system/rules/{k}/scheduled")["results"][0]["state"],"SUCCEEDED")
    def test_stale(self):
        k=self.rule();j=self.schedule(k,self.plan(k))
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["changed"]})
        self.now+=1000;self.assertEqual(work_once(self.app),"FAILED")
        self.assertEqual(self.org()["tags"],["changed"])
    def test_revocation(self):
        k=self.rule();self.schedule(k,self.plan(k));self.app.state.sec.revoke_grant(self.u,self.lib)
        self.now+=1000;self.assertEqual(work_once(self.app),"FAILED")
    def test_cancel(self):
        k=self.rule();j=self.schedule(k,self.plan(k))
        self.assertEqual(self.req("POST",f"/system/rules/{k}/scheduled/{j}/cancel")["state"],"CANCELLED")
        self.now+=1000;self.assertIsNone(work_once(self.app));self.assertEqual(self.org()["tags"],[])
    def test_rollback(self):
        from sqlalchemy import event
        k=self.rule();j=self.schedule(k,self.plan(k))
        db=self.app.state.db
        def fault(conn,cursor,statement,params,ctx,many):
            if statement.startswith("UPDATE rule_runs"):raise RuntimeError("fault")
        event.listen(db,"before_cursor_execute",fault)
        try:
            self.now+=1000;self.assertEqual(work_once(self.app),"FAILED")
        finally:event.remove(db,"before_cursor_execute",fault)
        self.assertEqual(self.org()["tags"],[]);self.assertEqual(self.org()["rating"],0)
    def test_restore_cancels(self):
        k=self.rule();j=self.schedule(k,self.plan(k))
        self.c.__exit__(None,None,None)
        snap=self.path.parent/"snap";dest=self.path.parent/"restored";save(self.path,snap);recover(snap,dest)
        self.app=make_app(dest);self.c=TestClient(self.app);self.c.__enter__();self.h=self.login()
        self.assertEqual(self.req("GET",f"/system/rules/{k}/scheduled")["results"][0]["state"],"CANCELLED")
        self.assertIsNone(work_once(self.app));self.assertEqual(self.org()["tags"],[])
