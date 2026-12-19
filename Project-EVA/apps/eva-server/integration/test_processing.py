import unittest,tempfile,sqlite3
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from contextlib import closing
from fastapi.testclient import TestClient
from server import initialize,build
from processing import extract,observe_external
from schema_version import upgrade
from schema import metadata
def package(name,xml,extra=None):
    b=BytesIO()
    with ZipFile(b,"w") as z:
        z.writestr(name,xml)
        for k,v in (extra or {}).items():z.writestr(k,v)
    return b.getvalue()
class Parsing(unittest.TestCase):
    def test_text(self):
        self.assertEqual(extract("中文".encode(),"a.md")[1:],("READY","中文"))
    def test_html(self):
        x=extract(b"<p>Hello &amp; world</p><script>bad()</script>","a.html")
        self.assertIn("Hello & world",x[2]);self.assertNotIn("bad()",x[2])
    def test_word(self):
        x=package("word/document.xml",'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:r><w:t>Word sample</w:t></w:r></w:p></w:document>')
        self.assertEqual(extract(x,"a.bin")[1:],("READY","Word sample"))
    def test_excel(self):
        ns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        x=package("xl/workbook.xml","<workbook/>",{"xl/worksheets/sheet1.xml":f'<worksheet xmlns="{ns}"><row><c t="inlineStr"><is><t>Sheet sample</t></is></c><c><v>42</v></c></row></worksheet>'})
        self.assertEqual(extract(x,"a.xlsx")[1:],("READY","Sheet sample\t42"))
    def test_pdf(self):
        from pypdf import PdfWriter
        b=BytesIO();w=PdfWriter();w.add_blank_page(width=100,height=100);w.write(b)
        self.assertEqual(extract(b.getvalue(),"x.bin")[1],"EMPTY")
    def test_pdf_text(self):
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
        w=PdfWriter();page=w.add_blank_page(width=200,height=200)
        font=DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})
        page[NameObject("/Resources")]=DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):w._add_object(font)})})
        stream=DecodedStreamObject();stream.set_data(b"BT /F1 12 Tf 20 100 Td (EVA sample) Tj ET")
        page[NameObject("/Contents")]=w._add_object(stream)
        b=BytesIO();w.write(b)
        self.assertIn("EVA sample",extract(b.getvalue(),"x.pdf")[2])
    def test_archive_limit(self):
        x=package("word/document.xml","a"*(8*1024*1024+1))
        self.assertEqual(extract(x,"x.docx")[1],"FAILED")
    def test_xml_entity(self):
        x=package("word/document.xml",'<!DOCTYPE x [<!ENTITY a "bad">]><x>&a;</x>')
        self.assertEqual(extract(x,"x.docx")[1],"FAILED")
    def test_invalid_pdf(self):
        self.assertEqual(extract(b"%PDF-1.7 invalid","x.pdf")[1],"FAILED")
    def test_binary(self):
        self.assertEqual(extract(b"abc\x00","a.txt")[1],"UNSUPPORTED")
    def test_truncation(self):
        self.assertEqual(extract(b"a"*500001,"x.txt")[1],"TRUNCATED")
    def test_external(self):
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/"source.txt";f.write_bytes(b"alpha");a=observe_external(f);f.write_bytes(b"beta");b=observe_external(f)
            self.assertNotEqual(a["sha256"],b["sha256"]);self.assertEqual(f.read_bytes(),b"beta")
            f.unlink()
            with self.assertRaises(FileNotFoundError):observe_external(f)
class API(unittest.TestCase):
    def test_cache_revision_permissions_and_migration(self):
        with tempfile.TemporaryDirectory() as td:
            u,lib,a,b,d=initialize(td,"owner","synthetic-password-123")
            with TestClient(build(td)) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                path=f"/documents/{d}/extraction"
                self.assertEqual(c.get(path).status_code,401)
                self.assertEqual(c.post(path,headers=h).json()["state"],"READY")
                self.assertTrue(c.get(path,headers=h).json()["cached"])
                c.put(f"/documents/{d}/content",headers=h,json={"text":"new content","expected_revision":0})
                r=c.get(path,headers=h).json();self.assertEqual(r["text"],"new content");self.assertFalse(r["cached"])
                sec=c.app.state.sec;reader=sec.add_user("reader","synthetic-reader-123");sec.grant(reader,lib,"reader")
                rh={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"reader","password":"synthetic-reader-123"}).json()["access_token"]}
                self.assertEqual(c.get(path,headers=rh).status_code,200);self.assertEqual(c.post(path,headers=rh).status_code,404)
                sec.revoke_grant(reader,lib);self.assertEqual(c.get(path,headers=rh).status_code,404)
            with closing(sqlite3.connect(Path(td)/"eva.sqlite")) as db,db:
                db.execute("DROP TABLE pdf_annotations");db.execute("DROP TABLE rule_runs");db.execute("DROP TABLE smart_rules");db.execute("DROP TABLE smart_groups");db.execute("DROP TABLE extracted_content");db.execute("PRAGMA user_version=2")
            upgrade(td,metadata)
            with TestClient(build(td)) as c:self.assertEqual(c.get(path,headers=h).json()["text"],"new content")
