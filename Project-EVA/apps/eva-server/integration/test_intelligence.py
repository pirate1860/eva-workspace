import unittest,tempfile
from fastapi.testclient import TestClient
from server import initialize,build
from intelligence import features,vectors,similarity
class Math(unittest.TestCase):
    def test_chinese(self):
        self.assertEqual(features("知识管理")["知识"],1)
        self.assertEqual(features("ＡＢＣ abc")["abc"],2)
    def test_cosine(self):
        v=vectors({"a":features("database index"),"b":features("database index"),"c":features("garden flower")})
        self.assertAlmostEqual(similarity(v["a"],v["b"])[0],1)
        self.assertEqual(similarity(v["a"],v["c"])[0],0)
class API(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.u,self.lib,self.a,self.b,self.d=initialize(self.tmp.name,"owner","synthetic-password-123")
        self.c=TestClient(build(self.tmp.name));self.c.__enter__()
        self.h=self.login("owner","synthetic-password-123")
        self.req("PUT",f"/documents/{self.d}/content",{"text":"数据库索引 PostgreSQL 查询优化","expected_revision":0})
        self.index(self.d)
        self.k=self.create("related.md","数据库索引 PostgreSQL 查询优化",self.a)
        self.z=self.create("unrelated.md","园艺花卉种植",self.b)
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n,p):
        r=self.c.post("/auth/login",json={"username":n,"password":p});self.assertEqual(r.status_code,200);return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,path,body=None,h=None):return self.c.request(m,path,json=body,headers=h or self.h)
    def index(self,k):self.assertEqual(self.req("POST",f"/documents/{k}/extraction").status_code,200)
    def create(self,n,t,g):
        r=self.req("POST","/documents",{"library_id":self.lib,"group_id":g,"name":n,"text":t});self.assertEqual(r.status_code,201);k=r.json()["id"];self.index(k);return k
    def result(self):
        r=self.req("GET",f"/documents/{self.d}/intelligence");self.assertEqual(r.status_code,200,r.text);return r.json()
    def test_related(self):
        r=self.result();self.assertEqual([x["id"] for x in r["related"]],[self.k]);self.assertAlmostEqual(r["related"][0]["score"],1);self.assertIn("postgresql",r["related"][0]["shared_terms"])
    def test_classification_read_only(self):
        before=self.req("GET",f"/documents/{self.d}/details").json()
        r=self.result();self.assertEqual(r["classifications"][0]["id"],self.a)
        self.assertEqual(before,self.req("GET",f"/documents/{self.d}/details").json())
    def test_edit_invalidates(self):
        self.req("PUT",f"/documents/{self.k}/content",{"text":"园艺花卉","expected_revision":0})
        self.assertEqual(self.result()["related"],[])
    def test_rename_invalidates(self):
        self.req("PUT",f"/documents/{self.k}/name",{"name":"renamed.md"})
        self.assertEqual(self.result()["related"],[])
    def test_source_missing(self):
        self.req("PUT",f"/documents/{self.d}/content",{"text":"new","expected_revision":1})
        self.assertFalse(self.result()["source_ready"])
    def test_trash(self):
        self.req("DELETE",f"/documents/{self.k}/placements/{self.a}")
        self.assertEqual(self.result()["related"],[])
    def test_permission(self):
        path=f"/documents/{self.d}/intelligence"
        self.assertEqual(self.c.get(path).status_code,401)
        sec=self.c.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.assertEqual(self.req("GET",path,h=h).status_code,404)
        sec.grant(u,self.lib,"reader");self.assertEqual(self.req("GET",path,h=h).status_code,200)
        sec.revoke_grant(u,self.lib);self.assertEqual(self.req("GET",path,h=h).status_code,404)
    def test_cross_library(self):
        from repository import Repository
        from storage import LocalStorage
        from pathlib import Path
        repo=Repository(self.c.app.state.db,LocalStorage(Path(self.tmp.name)/"objects"))
        lib=repo.library("other");g=repo.group(lib,"other");self.c.app.state.sec.grant(self.u,lib,"owner")
        k=repo.create(lib,g,"secret.md","数据库索引 PostgreSQL 查询优化".encode());self.index(k)
        self.assertNotIn(k,[x["id"] for x in self.result()["related"]])
    def test_replicant_dedup(self):
        self.req("POST",f"/documents/{self.k}/replicate",{"group_id":self.b})
        self.assertEqual([x["id"] for x in self.result()["related"]],[self.k])
