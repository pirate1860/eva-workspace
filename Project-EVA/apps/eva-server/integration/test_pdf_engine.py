import unittest,tempfile,sqlite3,shutil
from pathlib import Path
from contextlib import closing
from io import BytesIO
from PIL import Image
from pypdf import PdfWriter
from fastapi.testclient import TestClient
from server import initialize,build
from schema_version import upgrade
from schema import metadata
from maintenance import backup,restore
from repository import Repository
from storage import LocalStorage
def fixture():
    from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
    w=PdfWriter();page=w.add_blank_page(width=400,height=200)
    font=DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})
    page[NameObject("/Resources")]=DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):w._add_object(font)})})
    stream=DecodedStreamObject();stream.set_data(b"BT /F1 30 Tf 30 100 Td (EVA SAMPLE) Tj ET")
    page[NameObject("/Contents")]=w._add_object(stream)
    w.add_blank_page(width=400,height=200)
    b=BytesIO();w.write(b);return b.getvalue()
class PDF(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"data"
        self.u,self.lib,self.a,self.b,_=initialize(self.path,"owner","synthetic-password-123")
        self.c=TestClient(build(self.path));self.c.__enter__()
        self.repo=Repository(self.c.app.state.db,LocalStorage(self.path/"objects"))
        self.data=fixture();self.k=self.repo.create(self.lib,self.a,"sample.pdf",self.data)
        self.h=self.login("owner","synthetic-password-123");self.base=f"/documents/{self.k}/pdf"
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n,p):
        r=self.c.post("/auth/login",json={"username":n,"password":p});self.assertEqual(r.status_code,200);return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,path,body=None,h=None):return self.c.request(m,path,json=body,headers=h or self.h)
    def add(self,**kw):
        return self.req("POST",self.base+"/annotations",{"expected_revision":0,"page":0,"kind":"highlight","x":0.1,"y":0.2,"w":0.5,"h":0.1,"note":"sample",**kw})
    def test_info_and_render(self):
        self.assertEqual(self.req("GET",self.base).json()["pages"],2)
        r=self.req("GET",self.base+"/pages/0?revision=0")
        self.assertEqual(r.status_code,200,r.text if r.status_code!=200 else "")
        with Image.open(BytesIO(r.content)) as im:
            self.assertEqual(im.size,(600,300));self.assertLess(min(im.convert("L").getextrema()),100)
    def test_bounds(self):
        self.assertEqual(self.req("GET",self.base+"/pages/2?revision=0").status_code,404)
        self.assertEqual(self.add(x=0.9,w=0.5).status_code,400)
        self.assertEqual(self.add(page=2).status_code,404)
    def test_annotation_immutable(self):
        r=self.add();self.assertEqual(r.status_code,201,r.text)
        self.assertEqual(self.req("GET",self.base+"/annotations").json()[0]["note"],"sample")
        self.assertEqual(self.repo.read(self.k),self.data)
        self.assertEqual(self.req("DELETE",self.base+"/annotations/"+r.json()["id"]+"?revision=0").status_code,200)
        self.assertEqual(self.req("GET",self.base+"/annotations").json(),[])
    def test_revision(self):
        self.add();self.repo.edit(self.k,self.data+b"\n",0)
        self.assertEqual(self.req("GET",self.base+"/pages/0?revision=0").status_code,409)
        self.assertEqual(self.req("GET",self.base+"/annotations").json(),[])
        self.assertEqual(self.add().status_code,409)
    def test_permissions(self):
        sec=self.c.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.assertEqual(self.req("GET",self.base,h=h).status_code,404)
        sec.grant(u,self.lib,"reader")
        self.assertEqual(self.req("GET",self.base,h=h).status_code,200)
        self.assertEqual(self.req("POST",self.base+"/pages/0/ocr?revision=0",h=h).status_code,404)
        sec.revoke_grant(u,self.lib);self.assertEqual(self.req("GET",self.base,h=h).status_code,404)
    def test_invalid_pdf(self):
        k=self.repo.create(self.lib,self.a,"bad.pdf",b"%PDF-1.7 broken")
        self.assertEqual(self.req("GET",f"/documents/{k}/pdf").status_code,422)
    def test_ocr(self):
        if not shutil.which("tesseract"):self.skipTest("OCR unavailable")
        r=self.req("POST",self.base+"/pages/0/ocr?revision=0&lang=eng")
        self.assertEqual(r.status_code,200,r.text);self.assertIn("EVA SAMPLE",r.json()["text"])
    def test_ocr_language(self):
        self.assertEqual(self.req("POST",self.base+"/pages/0/ocr?revision=0&lang=invalid").status_code,400)
    def test_backup(self):
        self.add();self.c.__exit__(None,None,None)
        snap=self.path.parent/"backup";dest=self.path.parent/"restored";backup(self.path,snap);restore(snap,dest)
        self.c=TestClient(build(dest));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
        self.assertEqual(len(self.req("GET",self.base+"/annotations").json()),1)
    def test_upgrade(self):
        self.c.__exit__(None,None,None)
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c,c:
            c.execute("DROP TABLE pdf_annotations");c.execute("PRAGMA user_version=5")
        upgrade(self.path,metadata)
        self.c=TestClient(build(self.path));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
        self.assertEqual(self.add().status_code,201)
