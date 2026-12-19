import unittest,tempfile,sys,hashlib,json,shutil
from pathlib import Path
from io import BytesIO
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bootstrap import metadata as core_metadata
from server import initialize,build
from fastapi.testclient import TestClient
from repository import Repository
from storage import LocalStorage
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader,PdfWriter
from jobs.job_queue import Queue,metadata as jobs_metadata,LostLease
from jobs.worker import run_once
from search.index_engine import metadata as index_metadata,enqueue_index,handler as index_handler,search
from search_engine import parse
from ocr_engine import metadata,pages,enqueue_ocr,handler,source
from sqlalchemy import select
def raster():
    im=Image.new("RGB",(1200,300),"white")
    draw=ImageDraw.Draw(im)
    try:font=ImageFont.truetype("DejaVuSans.ttf",90)
    except OSError:font=ImageFont.load_default(size=90)
    draw.text((60,80),"EVA ARCHIVE",font=font,fill="black")
    b=BytesIO();im.save(b,format="PDF",resolution=150);return b.getvalue()
def mixed():
    from test_pdf_engine import fixture
    w=PdfWriter();w.add_page(PdfReader(BytesIO(fixture())).pages[0]);w.add_page(PdfReader(BytesIO(raster())).pages[0])
    b=BytesIO();w.write(b);return b.getvalue()
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)
        self.u,self.lib,self.a,self.b,self.d=initialize(self.path,"owner","synthetic-password-123")
        self.c=TestClient(build(self.path));self.c.__enter__()
        self.db=self.c.app.state.db;self.sec=self.c.app.state.sec
        self.repo=Repository(self.db,LocalStorage(self.path/"objects"))
        for m in [jobs_metadata,index_metadata,metadata]:m.create_all(self.db)
        self.t=1000;self.q=Queue(self.db,lambda:self.t)
        r=self.c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
        self.h={"Authorization":"Bearer "+r.json()["access_token"]}
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def create(self,data):
        k=self.repo.create(self.lib,self.a,"scan.pdf",data)
        r=self.c.post(f"/documents/{k}/extraction",headers=self.h);self.assertEqual(r.status_code,200,r.text)
        return k
    def recognize(self,png,lang):return {"state":"READY","text":"EVA ARCHIVE","language":lang}
    def process(self,k,recognize=None):
        j=enqueue_ocr(self.q,self.sec,self.u,k)
        h=handler(self.db,self.repo,self.sec,recognize) if recognize else handler(self.db,self.repo,self.sec)
        self.assertEqual(run_once(self.q,"ocr",{"ocr_pdf":h}),"SUCCEEDED")
        return j
    def result(self,k):
        with self.db.connect() as c:return source(c,k)
    def test_actual_scan_search(self):
        if not shutil.which("tesseract"):self.skipTest("OCR unavailable")
        data=raster();k=self.create(data);self.assertEqual(self.result(k)["state"],"EMPTY")
        self.process(k)
        self.assertIn("EVA ARCHIVE",self.result(k)["text"])
        enqueue_index(self.q,k,source);self.assertEqual(run_once(self.q,"index",{"index_body":index_handler(self.db,source)}),"SUCCEEDED")
        r=search(self.db,self.sec,self.u,self.lib,parse("body:ARCHIVE"),source=source)
        self.assertEqual(r["results"][0]["id"],k);self.assertEqual(r["indexed"],1)
        self.assertEqual(self.repo.read(k),data)
    def test_native_priority(self):
        k=self.create(mixed());calls=[]
        def rec(png,lang):calls.append(1);return self.recognize(png,lang)
        self.process(k,rec);self.assertEqual(len(calls),1)
        text=self.result(k)["text"];self.assertIn("EVA SAMPLE",text);self.assertIn("EVA ARCHIVE",text)
        with self.db.connect() as c:self.assertEqual([r.state for r in c.execute(select(pages).order_by(pages.c.page))],["NATIVE","READY"])
    def test_truncated_fallback(self):
        k=self.create(raster());self.process(k,lambda p,l:{"state":"TRUNCATED","text":"partial"})
        self.assertEqual(self.result(k)["state"],"EMPTY")
    def test_stale_revision(self):
        k=self.create(raster());j=enqueue_ocr(self.q,self.sec,self.u,k);r=self.q.claim("w",["ocr_pdf"])
        result,effect=handler(self.db,self.repo,self.sec,self.recognize)(json.loads(r["payload"]))
        self.repo.edit(k,raster()+b"\\n",0)
        with self.assertRaises(RuntimeError):self.q.succeed(j,r["lease_token"],result,effect)
        with self.db.connect() as c:self.assertEqual(c.execute(select(pages)).all(),[])
    def test_lease(self):
        k=self.create(raster());j=enqueue_ocr(self.q,self.sec,self.u,k);r=self.q.claim("w",["ocr_pdf"],10)
        result,effect=handler(self.db,self.repo,self.sec,self.recognize)(json.loads(r["payload"]));self.t+=10
        with self.assertRaises(LostLease):self.q.succeed(j,r["lease_token"],result,effect)
    def test_revocation(self):
        k=self.create(raster());j=enqueue_ocr(self.q,self.sec,self.u,k);r=self.q.claim("w",["ocr_pdf"])
        result,effect=handler(self.db,self.repo,self.sec,self.recognize)(json.loads(r["payload"]))
        self.sec.revoke_grant(self.u,self.lib)
        with self.assertRaises(RuntimeError):self.q.succeed(j,r["lease_token"],result,effect)
    def test_dedup(self):
        k=self.create(raster());j=self.process(k,self.recognize)
        self.assertEqual(enqueue_ocr(self.q,self.sec,self.u,k),j)
    def test_permission(self):
        k=self.create(raster());u=self.sec.add_user("reader","synthetic-reader-123");self.sec.grant(u,self.lib,"reader")
        from security import Denied
        with self.assertRaises(Denied):enqueue_ocr(self.q,self.sec,u,k)
