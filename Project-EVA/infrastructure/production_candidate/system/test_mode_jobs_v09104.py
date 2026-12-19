import unittest,tempfile,json
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from sqlalchemy import delete,select,update
from search.index_engine import projection
from ocr.ocr_engine import pages,PROCESS_ENGINE
from test_pdf_engine import fixture
class ModeJobs(unittest.TestCase):
    def test_ocr_mode_dedup_and_worker(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
            def login(c):
                return {"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c);key=c.app.state.repo.create(lib,a,"native.pdf",fixture());url=f"/system/documents/{key}/ocr"
                old=c.post(url,headers=h).json()["id"]
                self.assertEqual(c.post(url,headers=h).json()["id"],old)
            with TestClient(make_app(path,start_worker=False,parser_mode="process")) as c:
                h=login(c);new=c.post(url,headers=h).json()["id"]
                self.assertNotEqual(old,new);self.assertEqual(c.post(url,headers=h).json()["id"],new)
                for _ in range(4):
                    if work_once(c.app) is None:break
                self.assertEqual(c.app.state.queue.status(old)["state"],"FAILED")
                self.assertEqual(c.app.state.queue.status(new)["state"],"SUCCEEDED")
                with c.app.state.db.connect() as conn:
                    self.assertEqual(set(conn.execute(select(pages.c.engine).where(pages.c.document_id==key)).scalars()),{PROCESS_ENGINE})
    def test_repair_missing_projection(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,key=init(path,"owner","synthetic-password-123")
            with TestClient(make_app(path,start_worker=False)) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                base=f"/system/documents/{key}"
                self.assertEqual(c.post(f"/documents/{key}/extraction",headers=h).status_code,200)
                first=c.post(base+"/index",headers=h).json()["id"]
                self.assertEqual(work_once(c.app),"SUCCEEDED")
                self.assertEqual(c.get(base+"/index-integrity",headers=h).json()["state"],"VALID")
                with c.app.state.db.begin() as conn:conn.execute(delete(projection).where(projection.c.document_id==key))
                self.assertEqual(c.get(base+"/index-integrity",headers=h).json()["state"],"MISSING")
                second=c.post(base+"/index",headers=h).json()["id"]
                self.assertNotEqual(first,second)
                self.assertEqual(c.post(base+"/index",headers=h).json()["id"],second)
                self.assertEqual(work_once(c.app),"SUCCEEDED")
                self.assertEqual(c.get(base+"/index-integrity",headers=h).json()["state"],"VALID")

    def test_ocr_missing_pages_repair(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
            with TestClient(make_app(path,start_worker=False)) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                key=c.app.state.repo.create(lib,a,"native.pdf",fixture())
                url=f"/system/documents/{key}/ocr"
                first=c.post(url,headers=h).json()["id"]
                self.assertEqual(work_once(c.app),"SUCCEEDED")
                self.assertEqual(c.post(url,headers=h).json()["id"],first)
                with c.app.state.db.begin() as conn:conn.execute(delete(pages).where(pages.c.document_id==key))
                second=c.post(url,headers=h).json()["id"]
                self.assertNotEqual(first,second)
                self.assertEqual(c.post(url,headers=h).json()["id"],second)
                self.assertEqual(work_once(c.app),"SUCCEEDED")
                self.assertEqual(c.post(url,headers=h).json()["id"],second)

    def test_ocr_terminal_repair(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
            with TestClient(make_app(path,start_worker=False)) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                key=c.app.state.repo.create(lib,a,"native.pdf",fixture())
                url=f"/system/documents/{key}/ocr";q=c.app.state.queue
                first=c.post(url,headers=h).json()["id"]
                q.cancel(first)
                second=c.post(url,headers=h).json()["id"]
                self.assertNotEqual(first,second)
                self.assertEqual(c.post(url,headers=h).json()["id"],second)
                job=q.claim("fault-injector",["ocr_pdf"])
                self.assertEqual(job["id"],second)
                q.fail(second,job["lease_token"],code="injected",retryable=False)
                third=c.post(url,headers=h).json()["id"]
                self.assertNotIn(third,(first,second))
                self.assertEqual(c.post(url,headers=h).json()["id"],third)
                self.assertEqual(work_once(c.app),"SUCCEEDED")
                self.assertEqual(c.post(url,headers=h).json()["id"],third)
                self.assertEqual(q.status(first)["state"],"CANCELLED")
                self.assertEqual(q.status(second)["state"],"FAILED")
    def test_index_stale_corrupt_repair(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,key=init(path,"owner","synthetic-password-123")
            with TestClient(make_app(path,start_worker=False)) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                base=f"/system/documents/{key}"
                self.assertEqual(c.post(f"/documents/{key}/extraction",headers=h).status_code,200)
                prev=c.post(base+"/index",headers=h).json()["id"]
                self.assertEqual(work_once(c.app),"SUCCEEDED")
                for expected,values in [("STALE",{"index_version":"old"}),("CORRUPT",{"text":"injected corruption"})]:
                    with c.app.state.db.begin() as conn:conn.execute(update(projection).where(projection.c.document_id==key).values(**values))
                    self.assertEqual(c.get(base+"/index-integrity",headers=h).json()["state"],expected)
                    new=c.post(base+"/index",headers=h).json()["id"]
                    self.assertNotEqual(prev,new)
                    self.assertEqual(c.post(base+"/index",headers=h).json()["id"],new)
                    self.assertEqual(work_once(c.app),"SUCCEEDED")
                    self.assertEqual(c.get(base+"/index-integrity",headers=h).json()["state"],"VALID")
                    self.assertEqual(c.post(base+"/index",headers=h).json()["id"],new)
                    prev=new
