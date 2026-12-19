import unittest,tempfile,sqlite3
from pathlib import Path
from contextlib import closing
from fastapi.testclient import TestClient
from server import initialize,build
from schema_version import upgrade
from schema import metadata
from maintenance import backup,restore
class Rules(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"data"
        self.u,self.lib,self.a,self.b,self.d=initialize(self.path,"owner","synthetic-password-123")
        self.c=TestClient(build(self.path));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n,p):
        r=self.c.post("/auth/login",json={"username":n,"password":p});self.assertEqual(r.status_code,200);return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,path,body=None,h=None):return self.c.request(m,path,json=body,headers=h or self.h)
    def create(self,kind="add_tag",value="研究",q="name:EVA",source=None):
        r=self.req("POST",f"/libraries/{self.lib}/rules",{"name":"Rule","query":q,"action":{"kind":kind,"value":value,"source_group_id":source}})
        self.assertEqual(r.status_code,201,r.text);return r.json()["id"]
    def preview(self,k):
        r=self.req("POST",f"/rules/{k}/preview");self.assertEqual(r.status_code,200,r.text);return r.json()
    def execute(self,k,p):
        return self.req("POST",f"/rules/{k}/execute",{x:p[x] for x in ("run_id","preview_digest")})
    def org(self):return self.req("GET",f"/documents/{self.d}/organization").json()
    def test_preview_and_execute(self):
        k=self.create();p=self.preview(k);self.assertEqual(len(p["changes"]),1);self.assertEqual(self.org()["tags"],[])
        r=self.execute(k,p);self.assertEqual(r.status_code,200,r.text);self.assertEqual(self.org()["tags"],["研究"])
        self.assertEqual(self.execute(k,p).json(),r.json());self.assertEqual(len(self.req("GET",f"/rules/{k}/runs").json()),1)
    def test_stale_preview(self):
        k=self.create();p=self.preview(k);self.req("PUT",f"/documents/{self.d}/tags",{"tags":["other"]})
        self.assertEqual(self.execute(k,p).status_code,409);self.assertEqual(self.org()["tags"],["other"])
    def test_remove_tag(self):
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["研究","keep"]})
        k=self.create("remove_tag");self.assertEqual(self.execute(k,self.preview(k)).status_code,200);self.assertEqual(self.org()["tags"],["keep"])
    def test_rating(self):
        self.req("PUT",f"/documents/{self.d}/properties",{"comment":"keep","rating":1})
        k=self.create("set_rating","5");self.assertEqual(self.execute(k,self.preview(k)).status_code,200)
        self.assertEqual((self.org()["rating"],self.org()["comment"]),(5,"keep"))
    def test_move(self):
        k=self.create("move",self.a,source=self.b);self.assertEqual(self.execute(k,self.preview(k)).status_code,200)
        self.assertEqual(self.req("GET",f"/groups/{self.a}/documents").json()[0]["id"],self.d)
        self.assertEqual(self.req("GET",f"/groups/{self.b}/documents").json(),[])
    def test_unknown(self):
        k=self.create(q="NOT body:absent");self.assertEqual(self.preview(k)["matched"],0)
    def test_bad_action(self):
        for a in [{"kind":"delete","value":"x"},{"kind":"set_rating","value":"9"}]:
            r=self.req("POST",f"/libraries/{self.lib}/rules",{"name":"x","query":"name:EVA","action":a});self.assertIn(r.status_code,[400,422])
    def test_permission_revocation(self):
        k=self.create();p=self.preview(k);self.c.app.state.sec.revoke_grant(self.u,self.lib)
        self.assertEqual(self.execute(k,p).status_code,404)
    def test_edit_conflict(self):
        k=self.create();p=self.preview(k);b={"name":"new","query":"name:EVA","action":{"kind":"add_tag","value":"new"},"expected_revision":0}
        self.assertEqual(self.req("PUT",f"/rules/{k}",b).status_code,200)
        self.assertEqual(self.req("PUT",f"/rules/{k}",b).status_code,409)
        self.assertEqual(self.execute(k,p).status_code,409)
    def test_upgrade(self):
        self.c.__exit__(None,None,None)
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c,c:
            c.execute("DROP TABLE pdf_annotations");c.execute("DROP TABLE rule_runs");c.execute("DROP TABLE smart_rules");c.execute("PRAGMA user_version=4")
        upgrade(self.path,metadata)
        self.c=TestClient(build(self.path));self.c.__enter__();self.h=self.login("owner","synthetic-password-123");self.create()
    def test_backup(self):
        k=self.create();p=self.preview(k);self.execute(k,p);self.c.__exit__(None,None,None)
        snap=self.path.parent/"backup";dest=self.path.parent/"restored";backup(self.path,snap);restore(snap,dest)
        self.c=TestClient(build(dest));self.c.__enter__();self.h=self.login("owner","synthetic-password-123")
        self.assertEqual(self.execute(k,p).json()["changed"],1);self.assertEqual(self.org()["tags"],["研究"])

    def test_fabricated_preview(self):
        k=self.create();p=self.preview(k);p["run_id"]="a"*32
        self.assertEqual(self.execute(k,p).status_code,409);self.assertEqual(self.org()["tags"],[])
    def test_transaction_rollback(self):
        from sqlalchemy import event
        k=self.create();p=self.preview(k)
        db=self.c.app.state.db
        def fail(conn,cursor,statement,parameters,context,executemany):
            if statement.startswith("UPDATE rule_runs"):raise RuntimeError("injected failure")
        event.listen(db,"before_cursor_execute",fail)
        try:
            with self.assertRaises(RuntimeError):self.execute(k,p)
        finally:event.remove(db,"before_cursor_execute",fail)
        self.assertEqual(self.org()["tags"],[])
        self.assertEqual(self.execute(k,p).status_code,200)

    def test_rule_tag_cap(self):
        tags=[f"tag-{i}" for i in range(100)]
        self.assertEqual(self.req("PUT",f"/documents/{self.d}/tags",{"tags":tags}).status_code,200)
        k=self.create(value="overflow")
        self.assertEqual(self.req("POST",f"/rules/{k}/preview").status_code,409)
        self.assertEqual(len(self.org()["tags"]),100)
    def test_noop_match_identity_conflict(self):
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["done"]})
        k=self.create(value="done",q="name:EVA")
        p=self.preview(k);self.assertEqual(p["changes"],[])
        self.req("PUT",f"/documents/{self.d}/name",{"name":"different.txt"})
        other=self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":"EVA replacement.txt","text":"other"}).json()["id"]
        self.req("PUT",f"/documents/{other}/tags",{"tags":["done"]})
        self.assertEqual(self.execute(k,p).status_code,409)
