import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class Metadata(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login()
        self.base=f"/system/libraries/{self.lib}"
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n="owner",pw="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":n,"password":pw});self.assertEqual(r.status_code,200)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,body=None,code=200,h=None):
        r=self.c.request(m,url,json=body,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def field(self,kind):
        return self.req("POST",self.base+"/fields",{"name":kind,"kind":kind})["id"]
    def set(self,f,v):
        body={"document_ids":[self.d],"value":v}
        plan=self.req("POST",f"/system/fields/{f}/preview",body)
        self.req("POST",f"/system/fields/{f}/apply",{**body,"digest":plan["digest"]})
    def query(self,conditions,**kw):
        return self.req("POST",self.base+"/metadata-search",{"conditions":conditions,**kw})
    def test_types(self):
        for kind,v,op,target in [("number",12,"gt",10),("date","2026-12-15","le","2026-12-15"),("boolean",False,"eq",False),("text","研究 ARCHIVE","contains","archive")]:
            f=self.field(kind);self.set(f,v)
            self.assertEqual(self.query([{"field_id":f,"op":op,"value":target}])["total"],1)
    def test_missing_and_combination(self):
        f=self.field("number");g=self.field("boolean");self.set(f,5)
        c=[{"field_id":f,"op":"eq","value":5},{"field_id":g,"op":"exists"}]
        self.assertEqual(self.query(c)["total"],0)
        self.assertEqual(self.query(c,match="any")["total"],1)
        self.assertEqual(self.query([{"field_id":g,"op":"ne","value":True}])["total"],0)
        self.set(f,None);self.assertEqual(self.query([{"field_id":f,"op":"missing"}])["total"],1)
    def test_text_and_pagination(self):
        f=self.field("number");self.set(f,5)
        c=[{"field_id":f,"op":"eq","value":5}]
        self.assertEqual(self.query(c,query="name:EVA")["total"],1)
        self.assertEqual(self.query(c,query="name:impossible")["total"],0)
        self.assertEqual(self.query(c,offset=1)["results"],[])
    def test_invalid_type(self):
        f=self.field("number")
        for op,v in [("eq",True),("contains",2),("exists",1)]:
            self.req("POST",self.base+"/metadata-search",{"conditions":[{"field_id":f,"op":op,"value":v}]},400)
    def test_tag_merge(self):
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["old","new"]})
        self.req("POST",f"/documents/{self.d}/replicate",{"group_id":self.a})
        self.assertEqual(self.req("GET",self.base+"/tags")["results"],[{"tag":"new","count":1},{"tag":"old","count":1}])
        body={"old":"old","new":"new"}
        plan=self.req("POST",self.base+"/tags/preview",body)
        self.assertEqual(self.req("POST",self.base+"/tags/apply",{**body,"digest":plan["digest"]})["changed"],1)
        self.assertEqual(self.req("GET",f"/documents/{self.d}/organization")["tags"],["new"])
    def test_stale_tag_plan(self):
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["old"]})
        body={"old":"old","new":None};plan=self.req("POST",self.base+"/tags/preview",body)
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["old","other"]})
        self.req("POST",self.base+"/tags/apply",{**body,"digest":plan["digest"]},409)
    def test_access(self):
        f=self.field("number");sec=self.app.state.sec
        u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.req("GET",self.base+"/tags",code=404,h=h)
        sec.grant(u,self.lib,"reader")
        self.req("POST",self.base+"/metadata-search",{"conditions":[{"field_id":f,"op":"missing"}]},h=h)
        self.req("POST",self.base+"/tags/preview",{"old":"x","new":"y"},404,h=h)
        other=self.app.state.repo.library("other");sec.grant(self.u,other,"owner")
        fid=self.req("POST",f"/system/libraries/{other}/fields",{"name":"secret","kind":"text"})["id"]
        self.req("POST",self.base+"/metadata-search",{"conditions":[{"field_id":fid,"op":"missing"}]},404)
