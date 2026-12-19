import unittest,tempfile,sys
from pathlib import Path
from fastapi.testclient import TestClient
from fastapi import HTTPException
from server_system import init,make_app,work_once
from automation import actor_scope
from pdf_process_v0910 import call_pdf
from test_pdf_engine import fixture
from ocr.ocr_engine import source
class PDFProcessTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path,automation=True,start_worker=False,parser_mode="process")
        self.c=self.enterContext(TestClient(self.app))
        self.h={"Authorization":"Bearer "+self.c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    def create(self,data):
        with actor_scope(self.u):return self.app.state.repo.create(self.lib,self.a,"sample.pdf",data)
    def test_info_render(self):
        k=self.create(fixture());base=f"/documents/{k}/pdf"
        r=self.c.get(base,headers=self.h);self.assertEqual(r.status_code,200,r.text)
        self.assertGreater(r.json()["pages"],0)
        r=self.c.get(base+"/pages/0?revision=0",headers=self.h);self.assertEqual(r.status_code,200,r.text)
        self.assertTrue(r.content.startswith(bytes.fromhex("89504e47")))
    def test_timeout(self):
        with self.assertRaises(HTTPException) as e:call_pdf(fixture(),"info",timeout=.001)
        self.assertEqual(e.exception.status_code,504)
    def test_invalid_input(self):
        with self.assertRaises(HTTPException) as e:call_pdf(b"not PDF","info")
        self.assertEqual(e.exception.status_code,415)
    def test_actual_mixed_ocr(self):
        from PIL import Image,ImageDraw,ImageFont
        from io import BytesIO
        im=Image.new("RGB",(1400,320),"white")
        font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",100,index=2)
        ImageDraw.Draw(im).text((60,70),"知识管理 EVA ARCHIVE",font=font,fill="black")
        b=BytesIO();im.save(b,format="PDF",resolution=150)
        rule=self.c.post(f"/libraries/{self.lib}/rules",headers=self.h,json={"name":"Chinese","query":"body:知识管理","action":{"kind":"add_tag","value":"reviewed"}})
        self.assertEqual(rule.status_code,201,rule.text)
        rid=rule.json()["id"];url=f"/system/rules/{rid}/event-subscriptions"
        r=self.c.post(url,headers=self.h,json={"request_id":"b"*32,"expected_revision":0,"duration_minutes":60})
        self.assertEqual(r.status_code,200,r.text)
        k=self.create(b.getvalue())
        r=self.c.post(f"/documents/{k}/pdf/pages/0/ocr?revision=0&lang=eng%2Bchi_sim",headers=self.h)
        self.assertEqual(r.status_code,200,r.text)
        self.assertIn("知识管理",r.json()["text"].replace(" ",""));self.assertIn("EVA",r.json()["text"])
        self.app.state.auto_ocr_language="eng+chi_sim"
        for _ in range(10):
            if work_once(self.app) is None:break
        with self.app.state.db.connect() as c:
            text=self.app.state.text_source(c,k)["text"]
        self.assertIn("知识管理",text.replace(" ",""));self.assertIn("EVA",text)
        r=self.c.post("/search",headers=self.h,json={"library_id":self.lib,"query":"body:知识管理"})
        self.assertEqual(r.status_code,200,r.text)
        self.assertIn(k,[x["id"] for x in r.json()["results"]])
        r=self.c.get(url,headers=self.h);self.assertEqual(r.status_code,200,r.text)
        item=r.json()["results"][0];self.assertEqual(item["outcome"],"PREVIEW_READY")
        r=self.c.get(url+"/"+item["job_id"]+"/preview",headers=self.h)
        self.assertEqual(r.status_code,200,r.text);plan=r.json()
        self.assertEqual(plan["scope"]["document_id"],k)
        r=self.c.post(f"/rules/{rid}/execute",headers=self.h,json={a:plan[a] for a in ("run_id","preview_digest")})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self.c.get(f"/documents/{k}/organization",headers=self.h).json()["tags"],["reviewed"])
