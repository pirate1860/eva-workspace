import unittest,tempfile,re,shutil,subprocess
from pathlib import Path
from html.parser import HTMLParser
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
class Workspace(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login()
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,name="owner",password="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":name,"password":password});self.assertEqual(r.status_code,200,r.text)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,body=None,h=None,code=200):
        r=self.c.request(m,url,json=body,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def test_served_workspace(self):
        r=self.c.get("/workspace");self.assertEqual(r.status_code,200)
        self.assertIn("CORE EDITION / 0.8.3",r.text);self.assertIn("frame-ancestors 'none'",r.headers["content-security-policy"])
        self.assertIn('id="advancedFields"',r.text);self.assertIn('id="jobsPanel"',r.text)
        self.assertEqual(self.c.get("/libraries").status_code,401)
        self.assertEqual(self.c.get("/workspace",headers={"Host":"external.invalid"}).status_code,400)
    def test_static_ids(self):
        class Parser(HTMLParser):
            def __init__(self):super().__init__();self.ids=[]
            def handle_starttag(self,t,a):self.ids.extend(v for k,v in a if k=="id")
        html=self.c.get("/workspace").text;p=Parser();p.feed(html)
        self.assertEqual(len(p.ids),len(set(p.ids)))
        for key in ["login","nav","list","reader","inspect","pdfView","upload","advancedFields","namedVersions","jobsPanel"]:self.assertIn(key,p.ids)
    def test_job_listing(self):
        self.req("POST",f"/documents/{self.d}/extraction")
        job=self.req("POST",f"/system/documents/{self.d}/index")
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        r=self.req("GET",f"/system/documents/{self.d}/jobs")
        self.assertEqual(r["results"][0]["id"],job["id"]);self.assertEqual(r["results"][0]["state"],"SUCCEEDED")
        self.assertNotIn("payload",r["results"][0]);self.assertNotIn("lease_token",r["results"][0])
        self.assertFalse(r["truncated"])
    def test_job_permissions(self):
        sec=self.app.state.sec;u=sec.add_user("reader","synthetic-reader-123")
        h=self.login("reader","synthetic-reader-123")
        self.req("GET",f"/system/documents/{self.d}/jobs",h=h,code=404)
        sec.grant(u,self.lib,"reader")
        self.req("GET",f"/system/documents/{self.d}/jobs",h=h)
        self.req("POST",f"/system/documents/{self.d}/index",h=h,code=404)
    def test_workspace_advanced_contract(self):
        f=self.req("POST",f"/system/libraries/{self.lib}/fields",{"name":"Reviewed","kind":"boolean"})["id"]
        body={"document_ids":[self.d],"value":False};plan=self.req("POST",f"/system/fields/{f}/preview",body)
        self.req("POST",f"/system/fields/{f}/apply",{**body,"digest":plan["digest"]})
        self.assertIs(self.req("GET",f"/system/documents/{self.d}/fields")[f],False)
        self.req("PUT",f"/system/documents/{self.d}/versions/0/label",{"name":"Baseline","note":"note"})
        self.assertEqual(self.req("GET",f"/system/documents/{self.d}/versions")[0]["name"],"Baseline")
        self.req("PUT",f"/documents/{self.d}/content",{"text":"changed","expected_revision":0})
        self.assertEqual(self.req("POST",f"/system/documents/{self.d}/versions/0/restore",{"expected_revision":1})["revision"],2)
