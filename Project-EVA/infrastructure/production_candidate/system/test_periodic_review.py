import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from sqlalchemy import select
from smart_rules import runs
class Periodic(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"data";self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=self.enterContext(TestClient(self.app))
        self.clock=1000000000000;self.app.state.queue.clock=lambda:self.clock
        self.h=self.login("owner","synthetic-password-123")
        self.definition={"name":"Review","query":"name:EVA","action":{"kind":"add_tag","value":"Reviewed"}}
        self.rule=self.req("POST",f"/libraries/{self.lib}/rules",self.definition,201)["id"]
        self.url=f"/system/rules/{self.rule}/periodic-review"
        self.body={"request_id":"a"*32,"expected_revision":0,"interval_ms":60000,"occurrences":2}
    def login(self,n,pw):
        r=self.c.post("/auth/login",json={"username":n,"password":pw});r.raise_for_status()
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,b=None,code=200,h=None):
        r=self.c.request(m,url,json=b,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def start(self):return self.req("POST",self.url,self.body)
    def tick(self):self.clock+=60000;return work_once(self.app)
    def jobs(self):return self.req("GET",self.url)["results"]
    def tags(self):return self.req("GET",f"/documents/{self.d}/organization")["tags"]
    def test_preview_only_then_approve(self):
        self.start();self.assertIsNone(work_once(self.app));self.assertEqual(self.tick(),"SUCCEEDED")
        self.assertNotIn("Reviewed",self.tags());first=next(j for j in self.jobs() if j["ordinal"]==1)["result"]
        self.assertTrue(first["approval_required"])
        self.req("POST",f"/rules/{self.rule}/execute",{k:first[k] for k in ("run_id","preview_digest")})
        self.assertIn("Reviewed",self.tags())
        self.assertEqual(self.tick(),"SUCCEEDED");self.assertEqual(len(self.jobs()),2)
        self.assertIsNone(self.tick())
    def test_idempotent_submission(self):
        a=self.start();self.assertEqual(self.start()["id"],a["id"])
        self.req("POST",self.url,{**self.body,"occurrences":3},409)
        self.assertEqual(len(self.jobs()),1)
    def test_cancel_stops_chain(self):
        j=self.start();self.req("POST",self.url+"/"+j["id"]+"/cancel")
        self.assertIsNone(self.tick());self.assertEqual(len(self.jobs()),1)
        self.assertNotIn("Reviewed",self.tags())
    def test_rule_revision_change(self):
        self.start();self.req("PUT",f"/rules/{self.rule}",{**self.definition,"expected_revision":0})
        self.assertEqual(self.tick(),"FAILED");self.assertEqual(len(self.jobs()),1)
    def test_reader_denied(self):
        u=self.app.state.sec.add_user("reader","synthetic-reader-123");self.app.state.sec.grant(u,self.lib,"reader")
        h=self.login("reader","synthetic-reader-123")
        self.req("POST",self.url,self.body,404,h)
        self.req("GET",self.url,code=404,h=h)
    def test_stale_approval(self):
        self.start();self.assertEqual(self.tick(),"SUCCEEDED")
        result=next(j for j in self.jobs() if j["ordinal"]==1)["result"]
        self.req("PUT",f"/rules/{self.rule}",{**self.definition,"expected_revision":0})
        self.req("POST",f"/rules/{self.rule}/execute",{k:result[k] for k in ("run_id","preview_digest")},409)
        self.assertNotIn("Reviewed",self.tags())
    def test_bounds(self):
        for b in ({"occurrences":31},{"interval_ms":59999},{"occurrences":1}):
            self.req("POST",self.url,{**self.body,**b},422)
        self.req("POST",self.url,{**self.body,"expected_revision":1},409)

    def test_revoked_grant_stops_chain(self):
        self.start();self.app.state.sec.revoke_grant(self.u,self.lib)
        self.assertEqual(self.tick(),"FAILED")
        self.app.state.sec.grant(self.u,self.lib,"owner")
        self.assertEqual(len(self.jobs()),1);self.assertNotIn("Reviewed",self.tags())
    def test_reopen_preserves_pending(self):
        j=self.start()
        other=make_app(self.path)
        try:
            other.state.queue.clock=lambda:self.clock
            self.clock+=60000
            self.assertEqual(work_once(other),"SUCCEEDED")
            self.assertEqual(len(self.jobs()),2)
        finally:other.state.db.dispose()
    def test_restore_cancels_pending(self):
        from system_backup import save,recover
        j=self.start()
        snap=self.path.parent/"backup";dest=self.path.parent/"restored"
        save(self.path,snap);recover(snap,dest)
        other=make_app(dest)
        try:
            other.state.queue.clock=lambda:self.clock+60000
            self.assertEqual(other.state.queue.status(j["id"])["state"],"CANCELLED")
            self.assertIsNone(work_once(other))
        finally:other.state.db.dispose()

    def test_approval_details_and_consumed(self):
        job=self.start()["id"];url=self.url+"/"+job+"/preview"
        self.req("GET",url,code=409);self.assertEqual(self.tick(),"SUCCEEDED")
        plan=self.req("GET",url);self.assertEqual(plan["changes"][0]["after"],["Reviewed"])
        self.req("POST",f"/rules/{self.rule}/execute",{k:plan[k] for k in ("run_id","preview_digest")})
        self.req("GET",url,code=409)
    def test_approval_actor_isolation(self):
        job=self.start()["id"];self.assertEqual(self.tick(),"SUCCEEDED")
        other=self.app.state.sec.add_user("editor","synthetic-editor-123");self.app.state.sec.grant(other,self.lib,"editor")
        h=self.login("editor","synthetic-editor-123")
        self.req("GET",self.url+"/"+job+"/preview",code=404,h=h)
        self.assertEqual(self.req("GET",self.url,h=h)["results"],[])
    def test_approval_detail_stale(self):
        job=self.start()["id"];self.assertEqual(self.tick(),"SUCCEEDED")
        self.req("PUT",f"/rules/{self.rule}",{**self.definition,"expected_revision":0})
        self.req("GET",self.url+"/"+job+"/preview",code=409)
    def test_integrity_receipt(self):
        import json
        from sqlalchemy import update
        from jobs.job_queue import jobs
        from system_integrity import check
        job=self.start()["id"];self.assertEqual(self.tick(),"SUCCEEDED")
        self.assertTrue(check(self.path)["ok"])
        row=self.app.state.queue.status(job);result=json.loads(row["result"]);result["run_id"]="0"*32
        with self.app.state.db.begin() as c:c.execute(update(jobs).where(jobs.c.id==job).values(result=json.dumps(result)))
        self.assertFalse(check(self.path)["ok"])
