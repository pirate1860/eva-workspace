import unittest,tempfile,time,json,sys,shutil
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import select,event
from server_system import init,make_app,work_once
from jobs.job_queue import jobs,events
from automation import actor_scope
class Automation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path,automation=True,start_worker=False)
        self.c=TestClient(self.app);self.c.__enter__()
        self.h={"Authorization":"Bearer "+self.c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def req(self,m,url,body=None,code=200):
        r=self.c.request(m,url,json=body,headers=self.h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def create(self,text="EVA AUTOMATION"):
        return self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":"note.txt","text":text},201)["id"]
    def rows(self):
        with self.app.state.db.connect() as c:return [dict(r) for r in c.execute(select(jobs)).mappings()]
    def drain(self):
        for i in range(20):
            if work_once(self.app) is None:return
        self.fail("chain did not terminate")
    def test_create_chain(self):
        k=self.create();self.assertEqual(len(self.rows()),1)
        self.drain();self.assertEqual(sorted(r["kind"] for r in self.rows()),["extract_body","index_body"])
        r=self.req("POST","/system/search",{"library_id":self.lib,"query":"body:AUTOMATION"})
        self.assertEqual(r["results"][0]["id"],k);self.assertEqual(r["indexed"],1)
    def test_edit_noop_and_stale(self):
        k=self.create("old text")
        self.req("PUT",f"/documents/{k}/content",{"text":"new text","expected_revision":0})
        self.req("PUT",f"/documents/{k}/content",{"text":"new text","expected_revision":1})
        self.assertEqual(len(self.rows()),2);self.drain()
        self.assertEqual(self.req("POST","/search",{"library_id":self.lib,"query":"body:old"})["total"],0)
        self.assertEqual(self.req("POST","/search",{"library_id":self.lib,"query":"body:new"})["total"],1)
    def test_rollback(self):
        def fail(conn,cursor,statement,parameters,context,executemany):
            if statement.startswith("INSERT INTO placements"):raise RuntimeError("fault")
        db=self.app.state.db;event.listen(db,"before_cursor_execute",fail)
        try:
            with self.assertRaises(RuntimeError):
                with actor_scope(self.u):self.app.state.repo.create(self.lib,self.a,"bad.txt",b"bad")
        finally:event.remove(db,"before_cursor_execute",fail)
        self.assertEqual(self.rows(),[])
    def test_revocation(self):
        self.create();self.app.state.sec.revoke_grant(self.u,self.lib)
        self.assertEqual(work_once(self.app),"FAILED")
        self.assertEqual(len(self.rows()),1)
    def test_restart_persistence(self):
        k=self.create();a=make_app(self.path)
        try:self.assertEqual(work_once(a),"SUCCEEDED");self.assertEqual(work_once(a),"SUCCEEDED")
        finally:a.state.db.dispose()
        self.assertEqual(self.req("POST","/search",{"library_id":self.lib,"query":"body:AUTOMATION"})["total"],1)
    def test_ocr_chain(self):
        if not shutil.which("tesseract"):self.skipTest("no tesseract")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ocr"))
        from test_ocr import raster
        with actor_scope(self.u):k=self.app.state.repo.create(self.lib,self.a,"scan.pdf",raster())
        self.drain()
        self.assertEqual(sorted(r["kind"] for r in self.rows()),["auto_ocr","extract_body","index_body"])
        self.assertEqual(self.req("POST","/search",{"library_id":self.lib,"query":"body:ARCHIVE"})["results"][0]["id"],k)
    def test_lifespan_worker(self):
        # No simultaneous worker instances: fixture has no worker.
        a=make_app(self.path,automation=True)
        with TestClient(a) as c:
            token=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]
            r=c.post("/documents",headers={"Authorization":"Bearer "+token},json={"library_id":self.lib,"group_id":self.a,"name":"worker.txt","text":"worker text"});self.assertEqual(r.status_code,201,r.text)
            for i in range(100):
                if len(self.rows())==2 and all(r["state"]=="SUCCEEDED" for r in self.rows()):break
                time.sleep(.05)
            else:self.fail("worker timeout")
        import threading
        self.assertFalse(any(t.name=="eva-worker" for t in threading.enumerate()))

    def test_rename_and_restore(self):
        k=self.create("original content");self.drain()
        self.req("PUT",f"/documents/{k}/name",{"name":"renamed.txt"});self.drain()
        self.req("PUT",f"/documents/{k}/content",{"text":"changed content","expected_revision":0});self.drain()
        self.req("POST",f"/system/documents/{k}/versions/0/restore",{"expected_revision":1});self.drain()
        self.assertEqual(self.req("POST","/search",{"library_id":self.lib,"query":"body:original"})["results"][0]["id"],k)
        self.assertEqual(len([r for r in self.rows() if r["kind"]=="extract_body"]),4)
        with self.app.state.db.connect() as c:
            self.assertEqual(len(list(c.execute(select(events).where(events.c.code=="document_event")))),4)
    def test_disabled_mode(self):
        a=make_app(self.path)
        with TestClient(a) as c:
            h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
            r=c.post("/documents",headers=h,json={"library_id":self.lib,"group_id":self.a,"name":"manual.txt","text":"manual"})
            self.assertEqual(r.status_code,201)
        self.assertEqual(self.rows(),[])
    def test_duplicate_and_replicate(self):
        k=self.create();self.drain()
        self.req("POST",f"/documents/{k}/replicate",{"group_id":self.b})
        self.assertEqual(len(self.rows()),2)
        other=self.req("POST",f"/documents/{k}/duplicate",{"group_id":self.b},201)["id"]
        self.drain()
        self.assertEqual(len(self.rows()),4)
        self.assertNotEqual(k,other)
