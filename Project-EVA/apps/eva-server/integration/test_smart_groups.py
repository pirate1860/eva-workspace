import unittest,tempfile,sqlite3
from pathlib import Path
from contextlib import closing
from fastapi.testclient import TestClient
from server import initialize,build
from schema_version import upgrade
from schema import metadata
from maintenance import backup,restore
class Smart(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"data"
        self.u,self.lib,self.a,self.b,self.d=initialize(self.path,"owner","synthetic-password-123")
        self.c=TestClient(build(self.path));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n,p):
        r=self.c.post("/auth/login",json={"username":n,"password":p});self.assertEqual(r.status_code,200);return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,path,body=None,h=None):return self.c.request(m,path,json=body,headers=h or self.h)
    def create(self,q="name:EVA"):
        r=self.req("POST",f"/libraries/{self.lib}/smart-groups",{"name":"Research","query":q});self.assertEqual(r.status_code,201,r.text);return r.json()["id"]
    def results(self,k):return self.req("GET",f"/smart-groups/{k}/results").json()
    def test_create_list_detail(self):
        k=self.create();self.assertEqual(self.req("GET",f"/libraries/{self.lib}/smart-groups").json()[0]["id"],k);self.assertEqual(self.req("GET",f"/smart-groups/{k}").json()["query"],"name:EVA")
    def test_dynamic_tags(self):
        k=self.create("tag:研究");self.assertEqual(self.results(k)["total"],0)
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["研究"]});self.assertEqual(self.results(k)["total"],1)
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":[]});self.assertEqual(self.results(k)["total"],0)
    def test_shared_query(self):
        q="name:EVA AND NOT tag:归档";k=self.create(q)
        r=self.req("POST","/search",{"query":q,"library_id":self.lib}).json()
        self.assertEqual(self.results(k)["results"],r["results"])
    def test_unknown_body(self):
        k=self.create("NOT body:absent");self.assertEqual(self.results(k)["total"],0)
        self.req("POST",f"/documents/{self.d}/extraction");self.assertEqual(self.results(k)["total"],1)
        self.req("PUT",f"/documents/{self.d}/content",{"text":"new","expected_revision":0});self.assertEqual(self.results(k)["total"],0)
    def test_trash_restore(self):
        k=self.create();self.req("DELETE",f"/documents/{self.d}/placements/{self.b}");self.assertEqual(self.results(k)["total"],0)
        self.req("POST",f"/documents/{self.d}/restore",{"group_id":self.a});self.assertEqual(self.results(k)["total"],1)
    def test_no_placements(self):
        k=self.create();before=self.req("GET",f"/documents/{self.d}/details").json()["placements"]
        self.results(k);self.assertEqual(self.req("DELETE",f"/smart-groups/{k}?expected_revision=0").status_code,200)
        self.assertEqual(self.req("GET",f"/documents/{self.d}/details").json()["placements"],before)
    def test_edit_conflict(self):
        k=self.create();path=f"/smart-groups/{k}"
        body={"name":"Changed","query":"name:absent","expected_revision":0}
        self.assertEqual(self.req("PUT",path,body).json()["revision"],1);self.assertEqual(self.results(k)["total"],0)
        self.assertEqual(self.req("PUT",path,body).status_code,409);self.assertEqual(self.req("DELETE",path+"?expected_revision=0").status_code,409)
    def test_invalid(self):
        for q in ["a OR","(x","unknown:x"]:
            self.assertEqual(self.req("POST",f"/libraries/{self.lib}/smart-groups",{"name":"x","query":q}).status_code,400)
    def test_permissions(self):
        k=self.create();sec=self.c.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.assertEqual(self.req("GET",f"/smart-groups/{k}/results",h=h).status_code,404)
        sec.grant(u,self.lib,"reader");self.assertEqual(self.req("GET",f"/smart-groups/{k}/results",h=h).status_code,200)
        self.assertEqual(self.req("PUT",f"/smart-groups/{k}",{"name":"x","query":"x","expected_revision":0},h).status_code,404)
        self.assertEqual(self.req("DELETE",f"/smart-groups/{k}?expected_revision=0",h=h).status_code,404)
        sec.revoke_grant(u,self.lib);self.assertEqual(self.req("GET",f"/smart-groups/{k}/results",h=h).status_code,404)
    def test_backup_restore(self):
        k=self.create();self.c.__exit__(None,None,None)
        snap=self.path.parent/"backup";dest=self.path.parent/"restored";backup(self.path,snap);restore(snap,dest)
        self.c=TestClient(build(dest));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
        self.assertEqual(self.results(k)["total"],1)
    def test_upgrade(self):
        self.c.__exit__(None,None,None)
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c,c:
            c.execute("DROP TABLE pdf_annotations");c.execute("DROP TABLE rule_runs");c.execute("DROP TABLE smart_rules");c.execute("DROP TABLE smart_groups");c.execute("PRAGMA user_version=3")
        with self.assertRaises(ValueError):build(self.path)
        upgrade(self.path,metadata)
        self.c=TestClient(build(self.path));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
        self.assertEqual(self.results(self.create())["total"],1)
