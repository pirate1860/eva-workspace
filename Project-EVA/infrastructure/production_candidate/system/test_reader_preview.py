import unittest,tempfile,io,zipfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
from reader_preview import markdown_blocks
class Reader(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login()
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n="owner",pw="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":n,"password":pw});self.assertEqual(r.status_code,200)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def create(self,name,data):return self.app.state.repo.create(self.lib,self.a,name,data)
    def preview(self,k,rev=0,h=None):return self.c.get(f"/system/documents/{k}/preview?revision={rev}",headers=self.h if h is None else h)
    def test_markdown(self):
        k=self.create("note.md",b"# Heading\n- item\n\x60\x60\x60js\n<script>alert(1)</script>\n\x60\x60\x60")
        r=self.preview(k);self.assertEqual(r.status_code,200,r.text)
        self.assertEqual([x["kind"] for x in r.json()["blocks"]],["heading","bullet","code"])
        self.assertEqual(r.json()["blocks"][-1]["text"],"<script>alert(1)</script>")
        self.assertIn("application/json",r.headers["content-type"])
    def test_revision(self):
        k=self.create("note.md",b"old")
        self.app.state.repo.edit(k,b"new",0)
        self.assertEqual(self.preview(k).status_code,409)
        self.assertEqual(self.preview(k,1).json()["blocks"][0]["text"],"new")
    def test_permissions(self):
        k=self.create("note.md",b"private")
        self.assertEqual(self.preview(k,h={}).status_code,401)
        sec=self.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.assertEqual(self.preview(k,h=h).status_code,404)
        sec.grant(u,self.lib,"reader");self.assertEqual(self.preview(k,h=h).status_code,200)
    def test_docx(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:z.writestr("word/document.xml",'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Archive report</w:t></w:r></w:p></w:body></w:document>')
        k=self.create("report.docx",buf.getvalue());r=self.preview(k)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()["blocks"][0]["text"],"Archive report")
    def test_xlsx(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("xl/workbook.xml","<workbook/>")
            z.writestr("xl/worksheets/sheet1.xml",'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row><c t="inlineStr"><is><t>Archive</t></is></c><c><v>42</v></c></row></sheetData></worksheet>')
        k=self.create("table.xlsx",buf.getvalue())
        self.assertEqual(self.preview(k).json()["blocks"][0]["text"],"Archive\\t42".replace("\\t","\t"))
    def test_bounds(self):
        k=self.create("note.md",b"line\n"*2100)
        r=self.preview(k).json();self.assertTrue(r["truncated"]);self.assertEqual(len(r["blocks"]),2000)
    def test_pdf_revision_annotation(self):
        from io import BytesIO
        from pypdf import PdfWriter
        w=PdfWriter();w.add_blank_page(200,200);b=BytesIO();w.write(b)
        k=self.create("page.pdf",b.getvalue())
        url=f"/documents/{k}/pdf/annotations"
        self.assertEqual(self.c.get(url+"?revision=1",headers=self.h).status_code,409)
        r=self.c.post(url,headers=self.h,json={"expected_revision":0,"page":0,"kind":"highlight","x":.1,"y":.1,"w":.2,"h":.2})
        self.assertEqual(r.status_code,201,r.text)
        self.assertEqual(len(self.c.get(url+"?revision=0",headers=self.h).json()),1)
        self.assertEqual(self.c.delete(url+"/"+r.json()["id"]+"?revision=0",headers=self.h).status_code,200)
        self.assertEqual(self.c.get(url+"?revision=0",headers=self.h).json(),[])
