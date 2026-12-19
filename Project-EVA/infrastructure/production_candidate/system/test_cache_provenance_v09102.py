import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
from sqlalchemy import select
from processing import cache
class CacheProvenance(unittest.TestCase):
    def test_mode_switch_restart(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system"
            u,lib,a,b,key=init(path,"owner","synthetic-password-123")
            def login(c):
                return {"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
            def extract(c,h):
                r=c.post(f"/documents/{key}/extraction",headers=h);self.assertEqual(r.status_code,200,r.text);return r.json()
            def search(c,h):
                r=c.post("/search",headers=h,json={"library_id":lib,"query":"body:本地"});self.assertEqual(r.status_code,200,r.text);return r.json()
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c);r=extract(c,h);self.assertEqual(r["parser_version"],"1")
                with c.app.state.db.connect() as conn:self.assertIsNotNone(c.app.state.text_source(conn,key))
            with TestClient(make_app(path,start_worker=False,parser_mode="process")) as c:
                h=login(c)
                with c.app.state.db.connect() as conn:self.assertIsNone(c.app.state.text_source(conn,key))
                self.assertEqual(search(c,h)["body_unavailable"],1)
                r=c.get(f"/documents/{key}/extraction",headers=h).json();self.assertFalse(r["cached"]);self.assertEqual(r["parser_version"],"1-process")
                self.assertEqual(extract(c,h)["parser_version"],"1-process")
                with c.app.state.db.connect() as conn:self.assertEqual(set(conn.execute(select(cache.c.parser_version).where(cache.c.document_id==key)).scalars()),{"1","1-process"})
                self.assertEqual(search(c,h)["body_unavailable"],0)
            with TestClient(make_app(path,start_worker=False,parser_mode="process")) as c:
                h=login(c);r=c.get(f"/documents/{key}/extraction",headers=h).json();self.assertTrue(r["cached"]);self.assertEqual(r["parser_version"],"1-process")
            with TestClient(make_app(path,start_worker=False)) as c:
                h=login(c);r=c.get(f"/documents/{key}/extraction",headers=h).json();self.assertTrue(r["cached"]);self.assertEqual(r["parser_version"],"1")

    def test_ocr_provenance_filter(self):
        from sqlalchemy import insert,update
        from ocr.ocr_engine import pages,source,ENGINE,PROCESS_ENGINE
        from automation import actor_scope
        from test_pdf_engine import fixture
        from processing import PROCESS_VERSION
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system"
            u,lib,a,b,unused=init(path,"owner","synthetic-password-123")
            app=make_app(path,start_worker=False,parser_mode="process")
            with TestClient(app):
                data=fixture()
                with actor_scope(u):key=app.state.repo.create(lib,a,"scan.pdf",data)
                sha=hashlib.sha256(data).hexdigest()
                with app.state.db.begin() as c:
                    c.execute(insert(cache).values(document_id=key,revision=0,parser_version=PROCESS_VERSION,sha256=sha,source_name="scan.pdf",mime="application/pdf",state="EMPTY",text=""))
                    c.execute(insert(pages).values(document_id=key,revision=0,sha256=sha,language="eng",page=0,engine=ENGINE,state="READY",text="old OCR",page_count=1))
                with app.state.db.connect() as c:self.assertIsNone(app.state.text_source(c,key))
                with app.state.db.begin() as c:c.execute(update(pages).where(pages.c.document_id==key).values(engine=PROCESS_ENGINE,text="new OCR"))
                with app.state.db.connect() as c:self.assertEqual(app.state.text_source(c,key)["text"],"new OCR")
