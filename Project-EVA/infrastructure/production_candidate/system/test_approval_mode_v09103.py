import unittest,tempfile,json
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from smart_rules import runs
from sqlalchemy import select,update
from security import audit
class ModeApproval(unittest.TestCase):
    def test_switch_back_cannot_revive(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system"
            u,lib,a,b,key=init(path,"owner","synthetic-password-123")
            def login(c):
                return {"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c)
                r=c.post(f"/libraries/{lib}/rules",headers=h,json={"name":"Mode","query":"name:EVA","action":{"kind":"add_tag","value":"reviewed"}})
                self.assertEqual(r.status_code,201,r.text);rid=r.json()["id"];base=f"/rules/{rid}"
                plan=c.post(base+"/preview",headers=h).json()
                old={k:plan[k] for k in ("run_id","preview_digest")}
                self.assertEqual(plan["parser_mode"],"inline")
                r=c.post(f"/system/rules/{rid}/schedule",headers=h,json={**old,"delay_ms":0})
                self.assertEqual(r.status_code,200,r.text)
            with TestClient(make_app(path,start_worker=False,parser_mode="process")) as c:
                h=login(c);self.assertEqual(c.post(base+"/execute",headers=h,json=old).status_code,409)
                self.assertEqual(work_once(c.app),"FAILED")
                with c.app.state.db.connect() as conn:self.assertEqual(json.loads(conn.execute(select(runs.c.result).where(runs.c.id==old["run_id"])).scalar_one())["approval_state"],"REVOKED")
                self.assertNotIn("reviewed",c.get(f"/documents/{key}/organization",headers=h).json()["tags"])
                plan=c.post(base+"/preview",headers=h).json()
                new={k:plan[k] for k in ("run_id","preview_digest")}
                self.assertEqual(plan["parser_mode"],"process")
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c)
                for receipt in (old,new):self.assertEqual(c.post(base+"/execute",headers=h,json=receipt).status_code,409)
                fresh=c.post(base+"/preview",headers=h).json()
                self.assertEqual(c.post(base+"/execute",headers=h,json={k:fresh[k] for k in ("run_id","preview_digest")}).status_code,200)
                self.assertIn("reviewed",c.get(f"/documents/{key}/organization",headers=h).json()["tags"])
    def test_same_mode_restart_and_legacy(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,key=init(path,"owner","synthetic-password-123")
            def login(c):return {"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c);rid=c.post(f"/libraries/{lib}/rules",headers=h,json={"name":"Mode","query":"name:EVA","action":{"kind":"add_tag","value":"reviewed"}}).json()["id"];base=f"/rules/{rid}"
                plans=[c.post(base+"/preview",headers=h).json() for _ in range(2)]
                with c.app.state.db.begin() as conn:
                    v=json.loads(conn.execute(select(runs.c.result).where(runs.c.id==plans[0]["run_id"])).scalar_one());v.pop("parser_mode")
                    conn.execute(update(runs).where(runs.c.id==plans[0]["run_id"]).values(result=json.dumps(v)))
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c)
                for i,plan in enumerate(plans):
                    r=c.post(base+"/execute",headers=h,json={k:plan[k] for k in ("run_id","preview_digest")});self.assertEqual(r.status_code,409 if i==0 else 200,r.text)

    def test_startup_revocation_audit_once(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,key=init(path,"owner","synthetic-password-123")
            with TestClient(make_app(path,start_worker=False)) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                rid=c.post(f"/libraries/{lib}/rules",headers=h,json={"name":"Audit","query":"name:EVA","action":{"kind":"add_tag","value":"reviewed"}}).json()["id"]
                receipt=c.post(f"/rules/{rid}/preview",headers=h).json()["run_id"]
            for mode in ("process","process","inline"):
                with TestClient(make_app(path,start_worker=False,parser_mode=mode)) as c:
                    with c.app.state.db.connect() as conn:
                        records=list(conn.execute(select(audit).where(audit.c.action=="approval_mode_revoked",audit.c.target==receipt)).mappings())
                        self.assertEqual(len(records),1)
                        self.assertIsNone(records[0]["actor"])
                        self.assertEqual(records[0]["outcome"],"ok")
                        self.assertEqual(json.loads(conn.execute(select(runs.c.result).where(runs.c.id==receipt)).scalar_one())["approval_state"],"REVOKED")
