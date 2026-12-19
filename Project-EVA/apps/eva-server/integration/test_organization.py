import unittest,tempfile,sqlite3
from contextlib import closing
from pathlib import Path
from fastapi.testclient import TestClient
from server import initialize,build
from schema_version import upgrade
from schema import metadata
from maintenance import inventory,backup,restore
class Organization(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"data"
        self.u,self.lib,self.a,self.b,self.d=initialize(self.path,"owner","synthetic-password-123")
        self.app=build(self.path);self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login("owner","synthetic-password-123")
    def tearDown(self):
        self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,name,password):
        r=self.c.post("/auth/login",json={"username":name,"password":password})
        self.assertEqual(r.status_code,200,r.text);return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,method,path,body=None,headers=None):
        return self.c.request(method,path,headers=headers or self.h,json=body)
    def group(self,parent=None):
        r=self.req("POST",f"/libraries/{self.lib}/groups",{"name":"Child","parent_id":parent})
        self.assertEqual(r.status_code,201,r.text);return r.json()["id"]
    def org(self,h=None):
        return self.req("GET",f"/documents/{self.d}/organization",headers=h).json()
    def test_hierarchy(self):
        g=self.group(self.a);child=self.group(g)
        rows={r["id"]:r for r in self.req("GET",f"/libraries/{self.lib}/tree").json()}
        self.assertEqual(rows[child]["parent_id"],g)
        self.assertEqual(self.req("PUT",f"/groups/{g}/parent",{"parent_id":self.b}).status_code,200)
        self.assertEqual(self.req("PUT",f"/groups/{g}/parent",{"parent_id":None}).status_code,200)
    def test_cycle(self):
        g=self.group(self.a)
        for parent in [g,self.a]:
            key=self.a
            self.assertEqual(self.req("PUT",f"/groups/{key}/parent",{"parent_id":parent}).status_code,409)
        self.assertTrue(inventory(self.path)["ok"])
    def test_rename_group(self):
        self.assertEqual(self.req("PUT",f"/groups/{self.a}/name",{"name":"Renamed"}).status_code,200)
        self.assertIn("Renamed",[r["name"] for r in self.req("GET",f"/libraries/{self.lib}/tree").json()])
    def test_rename_document(self):
        self.req("POST",f"/documents/{self.d}/replicate",{"group_id":self.a})
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/name",{"name":"Renamed.md"}).status_code,200)
        for g in [self.a,self.b]:self.assertEqual(self.req("GET",f"/groups/{g}/documents").json()[0]["name"],"Renamed.md")
    def test_move_last(self):
        self.assertEqual(self.req("POST",f"/documents/{self.d}/move",{"source_group_id":self.b,"target_group_id":self.a}).status_code,200)
        self.assertEqual(self.req("GET",f"/groups/{self.b}/documents").json(),[])
        self.assertEqual(self.req("GET",f"/groups/{self.a}/documents").json()[0]["id"],self.d)
        self.assertTrue(inventory(self.path)["ok"])
    def test_move_existing_target(self):
        self.req("POST",f"/documents/{self.d}/replicate",{"group_id":self.a})
        self.assertEqual(self.req("POST",f"/documents/{self.d}/move",{"source_group_id":self.b,"target_group_id":self.a}).status_code,200)
        self.assertEqual(len(self.req("GET",f"/documents/{self.d}/details").json()["placements"]),1)
    def test_tags(self):
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/tags",{"tags":["研究","研究"," EVA "]}).status_code,200)
        self.assertEqual(set(self.org()["tags"]),{"研究","EVA"})
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/tags",{"tags":[" "]}).status_code,400)
        self.assertEqual(set(self.org()["tags"]),{"研究","EVA"})
    def test_properties(self):
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/properties",{"comment":"note","rating":4}).status_code,200)
        self.assertEqual(self.org()["rating"],4)
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/properties",{"comment":"bad","rating":6}).status_code,422)
    def test_personal_favorites_and_reader(self):
        sec=self.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");sec.grant(u,self.lib,"reader")
        h=self.login("reader","synthetic-reader-123")
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/favorite",{"favorite":True},h).status_code,200)
        self.assertTrue(self.org(h)["favorite"]);self.assertFalse(self.org()["favorite"])
        self.assertEqual(len(self.req("GET",f"/libraries/{self.lib}/favorites",headers=h).json()),1)
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/tags",{"tags":["bad"]},h).status_code,404)
        self.assertEqual(self.req("POST",f"/libraries/{self.lib}/groups",{"name":"bad"},h).status_code,404)
    def test_cross_library(self):
        from repository import Repository
        from storage import LocalStorage
        r=Repository(self.app.state.db,LocalStorage(self.path/"objects"))
        lib=r.library("other");g=r.group(lib,"other");self.app.state.sec.grant(self.u,lib,"owner")
        self.assertEqual(self.req("PUT",f"/groups/{self.a}/parent",{"parent_id":g}).status_code,404)
        self.assertEqual(self.req("POST",f"/documents/{self.d}/move",{"source_group_id":self.b,"target_group_id":g}).status_code,404)
    def test_upgrade_v1(self):
        path=Path(self.tmp.name)/"old";initialize(path,"owner","synthetic-password-123")
        with closing(sqlite3.connect(path/"eva.sqlite")) as c,c:
            for t in ["pdf_annotations","rule_runs","smart_rules","smart_groups","extracted_content","group_parents","document_tags","favorites","document_properties"]:c.execute("DROP TABLE "+t)
            c.execute("PRAGMA user_version=1")
        with self.assertRaises(ValueError):build(path)
        upgrade(path,metadata)
        with TestClient(build(path)) as c:
            r=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"});self.assertEqual(r.status_code,200)
        self.assertTrue(inventory(path)["ok"])
    def test_backup_organization(self):
        self.group(self.a);self.req("PUT",f"/documents/{self.d}/tags",{"tags":["saved"]})
        self.c.__exit__(None,None,None)
        dest=Path(self.tmp.name)/"restored";snap=Path(self.tmp.name)/"backup"
        backup(self.path,snap);restore(snap,dest)
        self.app=build(dest);self.c=TestClient(self.app);self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
        self.assertEqual(self.org()["tags"],["saved"])
        self.assertTrue(any(g["parent_id"]==self.a for g in self.req("GET",f"/libraries/{self.lib}/tree").json()))
if __name__=="__main__":unittest.main()
