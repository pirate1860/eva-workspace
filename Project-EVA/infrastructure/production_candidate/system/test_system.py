import unittest,tempfile,sys,shutil
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once,expected_tables,MARKER
from sqlalchemy import inspect
class System(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login()
    def login(self,name="owner",password="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":name,"password":password})
        self.assertEqual(r.status_code,200,r.text)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def req(self,m,url,body=None,h=None,code=200):
        r=self.c.request(m,url,json=body,headers=self.h if h is None else h)
        self.assertEqual(r.status_code,code,r.text);return r.json()
    def test_index_workflow(self):
        self.req("POST",f"/documents/{self.d}/extraction")
        j=self.req("POST",f"/system/documents/{self.d}/index")
        self.assertEqual(j["state"],"PENDING");self.assertNotIn("lease_token",j)
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.assertEqual(self.req("GET",f"/system/jobs/{j['id']}")["state"],"SUCCEEDED")
        r=self.req("POST","/system/search",{"library_id":self.lib,"query":"body:EVA"})
        self.assertEqual(r["results"][0]["id"],self.d);self.assertEqual(r["indexed"],1)
    def test_advanced_workflow(self):
        f=self.req("POST",f"/system/libraries/{self.lib}/fields",{"name":"Status","kind":"text"})["id"]
        b={"document_ids":[self.d],"value":"reviewed"}
        plan=self.req("POST",f"/system/fields/{f}/preview",b)
        self.assertEqual(self.req("POST",f"/system/fields/{f}/apply",{**b,"digest":plan["digest"]})["changed"],1)
        self.assertEqual(self.req("GET",f"/system/documents/{self.d}/fields")[f],"reviewed")
        self.req("PUT",f"/system/documents/{self.d}/versions/0/label",{"name":"Baseline"})
        self.req("PUT",f"/documents/{self.d}/content",{"text":"new","expected_revision":0})
        self.assertEqual(self.req("POST",f"/system/documents/{self.d}/versions/0/restore",{"expected_revision":1})["revision"],2)
        self.assertEqual(self.req("GET",f"/system/documents/{self.d}/versions")[0]["name"],"Baseline")
    def test_permissions(self):
        sec=self.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");sec.grant(u,self.lib,"reader")
        h=self.login("reader","synthetic-reader-123")
        self.req("POST",f"/system/documents/{self.d}/index",h=h,code=404)
        self.req("GET",f"/system/documents/{self.d}/fields",h=h)
        sec.revoke_grant(u,self.lib)
        self.req("GET",f"/system/documents/{self.d}/fields",h=h,code=404)
        self.req("POST","/system/search",{"library_id":self.lib,"query":"EVA"},h={},code=401)
    def test_job_isolation(self):
        self.req("POST",f"/documents/{self.d}/extraction")
        j=self.req("POST",f"/system/documents/{self.d}/index")
        sec=self.app.state.sec;sec.add_user("outsider","synthetic-other-123")
        self.req("GET",f"/system/jobs/{j['id']}",h=self.login("outsider","synthetic-other-123"),code=404)
    def test_schema(self):
        self.assertEqual(set(inspect(self.app.state.db).get_table_names()),expected_tables())
        self.assertEqual(len(expected_tables()),31)
        self.assertIn("/system/search",self.app.openapi()["paths"])
    def test_ocr_search(self):
        if not shutil.which("tesseract"):self.skipTest("no tesseract")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ocr"))
        from test_ocr import raster
        data=raster();k=self.app.state.repo.create(self.lib,self.a,"scan.pdf",data)
        self.req("POST",f"/documents/{k}/extraction")
        self.req("POST",f"/system/documents/{k}/ocr")
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.req("POST",f"/system/documents/{k}/index")
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        r=self.req("POST","/system/search",{"library_id":self.lib,"query":"body:ARCHIVE"})
        self.assertEqual(r["results"][0]["id"],k);self.assertEqual(self.app.state.repo.read(k),data)

    def test_backup_restore(self):
        from system_backup import save,recover
        f=self.req("POST",f"/system/libraries/{self.lib}/fields",{"name":"Status","kind":"text"})["id"]
        b={"document_ids":[self.d],"value":"reviewed"};plan=self.req("POST",f"/system/fields/{f}/preview",b)
        self.req("POST",f"/system/fields/{f}/apply",{**b,"digest":plan["digest"]})
        self.req("POST",f"/documents/{self.d}/extraction")
        j=self.req("POST",f"/system/documents/{self.d}/index")
        # No writer active during backup in this isolated test.
        snap=Path(self.tmp.name)/"backup";dest=Path(self.tmp.name)/"restored"
        save(self.path,snap);recover(snap,dest)
        with TestClient(make_app(dest)) as c:
            self.assertEqual(c.get("/libraries",headers=self.h).status_code,401)
            token=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]
            h={"Authorization":"Bearer "+token}
            self.assertEqual(c.get(f"/system/jobs/{j['id']}",headers=h).json()["state"],"CANCELLED")
            self.assertEqual(c.get(f"/system/documents/{self.d}/fields",headers=h).json()[f],"reviewed")
        (snap/MARKER).write_text("tampered")
        with self.assertRaises(ValueError):recover(snap,Path(self.tmp.name)/"bad")
    def test_core_directory_rejected(self):
        from server import initialize
        path=Path(self.tmp.name)/"core";initialize(path,"owner","synthetic-password-123")
        with self.assertRaises(FileNotFoundError):make_app(path)
    def test_schema_tamper(self):
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c,c:c.execute("ALTER TABLE custom_values ADD COLUMN unexpected TEXT")
        with self.assertRaises(RuntimeError):make_app(self.path)

    def test_rebuild_after_restore(self):
        from system_backup import save,recover
        self.req("POST",f"/documents/{self.d}/extraction")
        j=self.req("POST",f"/system/documents/{self.d}/index")
        snap=Path(self.tmp.name)/"snap";dest=Path(self.tmp.name)/"dest"
        save(self.path,snap);recover(snap,dest)
        a=make_app(dest)
        with TestClient(a) as c:
            token=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]
            h={"Authorization":"Bearer "+token}
            url=f"/system/jobs/{j['id']}/rebuild"
            r=c.post(url,headers=h);self.assertEqual(r.status_code,200,r.text);new=r.json()
            self.assertNotEqual(j["id"],new["id"])
            self.assertEqual(c.post(url,headers=h).json()["id"],new["id"])
            self.assertEqual(work_once(a),"SUCCEEDED")
            self.assertEqual(c.get(f"/system/jobs/{j['id']}",headers=h).json()["state"],"CANCELLED")
    def test_corrupt_index_repair(self):
        from search.index_engine import postings
        from sqlalchemy import delete
        self.req("POST",f"/documents/{self.d}/extraction")
        j=self.req("POST",f"/system/documents/{self.d}/index");self.assertEqual(work_once(self.app),"SUCCEEDED")
        url=f"/system/documents/{self.d}/index-integrity"
        self.assertEqual(self.req("GET",url)["state"],"VALID")
        with self.app.state.db.begin() as c:c.execute(delete(postings).where(postings.c.document_id==self.d))
        self.assertEqual(self.req("GET",url)["state"],"CORRUPT")
        result=self.req("POST","/system/search",{"library_id":self.lib,"query":"body:EVA"})
        self.assertEqual(result["results"][0]["id"],self.d)
        self.req("POST",f"/system/jobs/{j['id']}/rebuild");self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.assertEqual(self.req("GET",url)["state"],"VALID")
    def test_revoked_index_actor(self):
        sec=self.app.state.sec;u=sec.add_user("editor","synthetic-editor-123");sec.grant(u,self.lib,"editor")
        h=self.login("editor","synthetic-editor-123")
        self.req("POST",f"/documents/{self.d}/extraction")
        j=self.req("POST",f"/system/documents/{self.d}/index",h=h)
        sec.revoke_grant(u,self.lib)
        self.assertEqual(work_once(self.app),"FAILED")
        self.req("POST",f"/system/jobs/{j['id']}/rebuild",h=h,code=404)
        self.req("POST",f"/system/jobs/{j['id']}/rebuild");self.assertEqual(work_once(self.app),"SUCCEEDED")
    def test_shared_ocr_consumers(self):
        if not shutil.which("tesseract"):self.skipTest("no tesseract")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ocr"))
        from test_ocr import raster
        k=self.app.state.repo.create(self.lib,self.a,"scan.pdf",raster())
        other=self.app.state.repo.create(self.lib,self.b,"related.txt",b"EVA ARCHIVE")
        for key in [k,other]:self.req("POST",f"/documents/{key}/extraction")
        self.req("POST",f"/system/documents/{k}/ocr");self.assertEqual(work_once(self.app),"SUCCEEDED")
        result=self.req("POST","/search",{"library_id":self.lib,"query":"body:ARCHIVE"})
        self.assertIn(k,[r["id"] for r in result["results"]])
        sg=self.req("POST",f"/libraries/{self.lib}/smart-groups",{"name":"Scans","query":"body:ARCHIVE"},code=201)
        self.assertIn(k,[r["id"] for r in self.req("GET",f"/smart-groups/{sg['id']}/results")["results"]])
        rule=self.req("POST",f"/libraries/{self.lib}/rules",{"name":"Archive","query":"body:ARCHIVE","action":{"kind":"add_tag","value":"archive"}},code=201)
        plan=self.req("POST",f"/rules/{rule['id']}/preview")
        self.assertIn(k,[r["id"] for r in plan["changes"]])
        intel=self.req("GET",f"/documents/{k}/intelligence")
        self.assertTrue(intel["source_ready"]);self.assertIn(other,[r["id"] for r in intel["related"]])

    def test_integrity_orphan(self):
        from system_integrity import check
        from documents.advanced import labels
        from sqlalchemy import insert
        self.assertTrue(check(self.path)["ok"])
        with self.app.state.db.begin() as c:c.execute(insert(labels).values(document_id=self.d,revision=999,name="orphan",note=""))
        r=check(self.path)
        self.assertFalse(r["ok"]);self.assertTrue(any("orphan named version" in x for x in r["issues"]))
