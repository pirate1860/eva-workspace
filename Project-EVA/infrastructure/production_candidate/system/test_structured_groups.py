import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class Structured(unittest.TestCase):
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
    def definition(self,f,value=False):
        return {"name":"Reading queue","query":"name:EVA","conditions":[{"field_id":f,"op":"eq","value":value}]}
    def create(self,f,value=False):
        return self.req("POST",self.base+"/structured-groups",self.definition(f,value),201)["id"]
    def results(self,k):
        return self.req("GET",f"/smart-groups/{k}/results")
    def test_dynamic_membership(self):
        f=self.field("boolean");k=self.create(f)
        self.assertEqual(self.results(k)["total"],0)
        self.set(f,False);self.assertEqual(self.results(k)["results"][0]["id"],self.d)
        self.set(f,True);self.assertEqual(self.results(k)["total"],0)
        self.set(f,None);self.assertEqual(self.results(k)["total"],0)
    def test_edit_and_legacy_guard(self):
        f=self.field("boolean");self.set(f,True);k=self.create(f)
        url=f"/system/structured-groups/{k}"
        self.assertEqual(self.req("GET",url)["conditions"][0]["value"],False)
        body={**self.definition(f,True),"expected_revision":0}
        self.req("PUT",url,body);self.assertEqual(self.results(k)["total"],1)
        self.req("PUT",url,body,409)
        self.req("PUT",f"/smart-groups/{k}",{"name":"overwrite","query":"name:EVA","expected_revision":1},409)
        self.req("DELETE",f"/smart-groups/{k}?expected_revision=1")
    def test_scope_and_invalid_type(self):
        f=self.field("boolean")
        self.req("POST",self.base+"/structured-groups",self.definition(f,1),400)
        other=self.app.state.repo.library("Other");self.app.state.sec.grant(self.u,other,"owner")
        self.req("POST",f"/system/libraries/{other}/structured-groups",self.definition(f),404)
    def test_reader(self):
        f=self.field("boolean");k=self.create(f)
        sec=self.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.req("GET",f"/smart-groups/{k}/results",code=404,h=h)
        sec.grant(u,self.lib,"reader")
        self.req("GET",f"/smart-groups/{k}/results",h=h)
        self.req("POST",self.base+"/structured-groups",self.definition(f),404,h=h)
        self.req("PUT",f"/system/structured-groups/{k}",{**self.definition(f),"expected_revision":0},404,h=h)
    def test_legacy(self):
        k=self.req("POST",f"/libraries/{self.lib}/smart-groups",{"name":"Legacy","query":"name:EVA"},201)["id"]
        self.assertEqual(self.results(k)["total"],1)
        self.req("GET",f"/system/structured-groups/{k}",code=409)
    def test_backup_restore(self):
        from system_backup import save,recover
        f=self.field("boolean");self.set(f,False);k=self.create(f)
        self.c.__exit__(None,None,None)
        snap=self.path.parent/"snap";dest=self.path.parent/"restored";save(self.path,snap);recover(snap,dest)
        self.app=make_app(dest);self.c=TestClient(self.app);self.c.__enter__();self.h=self.login()
        self.assertEqual(self.results(k)["total"],1)

    def test_invalid_saved_definition_diagnostic(self):
        from sqlalchemy import update
        from smart_groups import smart_groups
        from system_integrity import check
        f=self.field("boolean");k=self.create(f)
        with self.app.state.db.begin() as c:
            c.execute(update(smart_groups).where(smart_groups.c.id==k).values(query="eva-metadata-v1:{}"))
        self.assertFalse(check(self.path)["ok"])
