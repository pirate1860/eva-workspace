import unittest,tempfile,json
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from smart_rules import APPROVAL_TTL_MS,runs
from sqlalchemy import update
class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=self.enterContext(TestClient(self.app))
        self.now=1000000;self.app.state.approval_clock=lambda:self.now;self.app.state.queue.clock=lambda:self.now
        self.h=self.login(self.c)
        self.key=self.req("POST",f"/libraries/{self.lib}/rules",{"name":"Review","query":"name:EVA","action":{"kind":"add_tag","value":"reviewed"}},201)["id"]
        self.base=f"/rules/{self.key}"
    def login(self,c,name="owner",password="synthetic-password-123"):
        r=c.post("/auth/login",json={"username":name,"password":password});r.raise_for_status();return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,b=None,code=200,h=None):
        r=self.c.request(m,url,json=b,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def preview(self):
        p=self.req("POST",self.base+"/preview");return {k:p[k] for k in ("run_id","preview_digest")}
    def unchanged(self):
        self.assertNotIn("reviewed",self.req("GET",f"/documents/{self.d}/organization")["tags"])
    def test_expiry_boundary(self):
        p=self.preview();self.now+=APPROVAL_TTL_MS
        self.req("POST",self.base+"/execute",p,409);self.unchanged()
    def test_revoke_idempotent(self):
        p=self.preview()
        for _ in range(2):self.assertEqual(self.req("POST",self.base+"/revoke",p)["state"],"REVOKED")
        self.req("POST",self.base+"/execute",p,409);self.unchanged()
    def test_actor_isolation(self):
        p=self.preview();u=self.app.state.sec.add_user("editor","synthetic-editor-123");self.app.state.sec.grant(u,self.lib,"editor")
        h=self.login(self.c,"editor","synthetic-editor-123")
        self.req("POST",self.base+"/revoke",p,409,h);self.req("POST",self.base+"/execute",p,409,h)
        self.req("POST",self.base+"/execute",p)
    def test_legacy_rejected(self):
        p=self.preview()
        with self.app.state.db.begin() as c:c.execute(update(runs).where(runs.c.id==p["run_id"]).values(result=None))
        self.req("POST",self.base+"/execute",p,409);self.unchanged()
    def test_consumed_replay(self):
        p=self.preview();r=self.req("POST",self.base+"/execute",p)
        self.now+=APPROVAL_TTL_MS
        self.assertEqual(self.req("POST",self.base+"/execute",p),r)
        self.req("POST",self.base+"/revoke",p,409)
    def test_schedule_expiry(self):
        p=self.preview();self.now+=APPROVAL_TTL_MS-1000
        self.req("POST",f"/system/rules/{self.key}/schedule",{**p,"delay_ms":1000},409)
        self.unchanged()
    def test_worker_revoked(self):
        p=self.preview();self.req("POST",f"/system/rules/{self.key}/schedule",{**p,"delay_ms":1000})
        self.req("POST",self.base+"/revoke",p);self.now+=1000
        self.assertEqual(work_once(self.app),"FAILED");self.unchanged()
    def test_worker_expired(self):
        p=self.preview();self.req("POST",f"/system/rules/{self.key}/schedule",{**p,"delay_ms":1000})
        self.now+=APPROVAL_TTL_MS
        self.assertEqual(work_once(self.app),"FAILED");self.unchanged()
    def test_periodic_expiry(self):
        url=f"/system/rules/{self.key}/periodic-review"
        j=self.req("POST",url,{"request_id":"a"*32,"expected_revision":0,"interval_ms":60000,"occurrences":2})
        self.now+=60000;self.assertEqual(work_once(self.app),"SUCCEEDED")
        p=self.req("GET",url+"/"+j["id"]+"/preview")
        self.now+=APPROVAL_TTL_MS
        self.req("GET",url+"/"+j["id"]+"/preview",code=409)
        self.req("POST",self.base+"/execute",{k:p[k] for k in ("run_id","preview_digest")},409);self.unchanged()
    def test_restore_revokes_pending(self):
        from system_backup import save,recover
        p=self.preview();snap=self.path.parent/"snap";dest=self.path.parent/"restored"
        save(self.path,snap);recover(snap,dest)
        with TestClient(make_app(dest)) as other:
            h=self.login(other)
            self.assertEqual(other.post(self.base+"/execute",json=p,headers=h).status_code,409)
    def test_history_excludes_pending_and_revoked(self):
        p=self.preview();self.req("POST",self.base+"/revoke",p)
        self.preview();self.assertEqual(self.req("GET",self.base+"/runs"),[])
