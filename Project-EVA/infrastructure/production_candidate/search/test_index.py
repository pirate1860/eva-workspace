import unittest,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bootstrap import metadata as core_metadata
from server import initialize,build
from fastapi.testclient import TestClient
from jobs.job_queue import Queue,metadata as job_metadata,LostLease
from jobs.worker import run_once
from index_engine import metadata,enqueue_index,handler,search,projection,postings,grams
from search_engine import execute_query,parse
from sqlalchemy import select,update,event
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.u,self.lib,self.a,self.b,self.d=initialize(self.tmp.name,"owner","synthetic-password-123")
        self.c=TestClient(build(self.tmp.name));self.c.__enter__()
        self.db=self.c.app.state.db;self.sec=self.c.app.state.sec
        job_metadata.create_all(self.db);metadata.create_all(self.db)
        self.t=1000;self.q=Queue(self.db,lambda:self.t)
        r=self.c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
        self.h={"Authorization":"Bearer "+r.json()["access_token"]}
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def req(self,m,path,body=None):
        r=self.c.request(m,path,json=body,headers=self.h);self.assertIn(r.status_code,[200,201],r.text);return r.json()
    def create(self,name,text):
        k=self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":name,"text":text})["id"]
        self.req("POST",f"/documents/{k}/extraction");return k
    def index(self,k):
        j=enqueue_index(self.q,k);self.assertIsNotNone(j)
        self.assertEqual(run_once(self.q,"worker",{"index_body":handler(self.db)}),"SUCCEEDED");return j
    def compare(self,q,limit=50,offset=0):
        a=parse(q);ref=execute_query(self.db,self.sec,self.u,self.lib,a,100)
        got=search(self.db,self.sec,self.u,self.lib,a,limit,offset)
        self.assertEqual(got["results"],ref["results"][offset:offset+limit]);self.assertEqual(got["total"],ref["total"])
        self.assertEqual(got["body_unavailable"],ref["body_unavailable"]);return got
    def test_chinese_and_single_character(self):
        self.index(self.create("A.md","数据库索引与知识管理"))
        self.assertEqual(self.compare("body:数据库")["total"],1)
        self.assertEqual(self.compare("body:库")["indexed"],1)
    def test_false_positive_grams(self):
        self.index(self.create("A.md","ab bc ca"))
        self.assertEqual(self.compare("body:abc")["total"],0)
    def test_normalization(self):
        self.index(self.create("A.md","ＡＢＣ Straße"))
        self.assertEqual(self.compare("body:abc AND body:strasse")["total"],1)
    def test_boolean_unknown(self):
        self.index(self.create("A.md","研究"))
        for q in ["NOT body:研究","body:研究 OR name:EVA","NOT (body:研究 OR tag:归档)","name:EVA AND NOT body:研究"]:
            self.compare(q)
    def test_fallback(self):
        self.create("A.md","知识")
        self.assertEqual(self.compare("body:知识")["fallback"],1)
    def test_edit_stale(self):
        k=self.create("A.md","旧正文");j=enqueue_index(self.q,k)
        self.req("PUT",f"/documents/{k}/content",{"text":"新正文","expected_revision":0})
        self.assertEqual(run_once(self.q,"w",{"index_body":handler(self.db)}),"SUCCEEDED")
        self.assertEqual(self.compare("body:旧正文")["total"],0)
        self.req("POST",f"/documents/{k}/extraction");self.index(k)
        self.assertEqual(self.compare("body:新正文")["total"],1)
    def test_change_between_prepare_and_commit(self):
        k=self.create("A.md","旧正文");j=enqueue_index(self.q,k);r=self.q.claim("w",["index_body"])
        import json
        result,effect=handler(self.db)(json.loads(r["payload"]))
        self.req("PUT",f"/documents/{k}/content",{"text":"新正文","expected_revision":0})
        with self.assertRaises(RuntimeError):self.q.succeed(j,r["lease_token"],result,effect)
        with self.db.connect() as c:self.assertEqual(c.execute(select(projection)).all(),[])
    def test_lease_fencing(self):
        k=self.create("A.md","正文");j=enqueue_index(self.q,k);r=self.q.claim("w",["index_body"],10)
        import json
        result,effect=handler(self.db)(json.loads(r["payload"]));self.t+=10
        with self.assertRaises(LostLease):self.q.succeed(j,r["lease_token"],result,effect)
        with self.db.connect() as c:self.assertEqual(c.execute(select(projection)).all(),[])
    def test_rename_and_trash(self):
        k=self.create("A.md","正文");self.index(k)
        self.req("PUT",f"/documents/{k}/name",{"name":"A.bin"});self.compare("NOT body:正文")
        self.assertEqual(self.compare("body:正文")["total"],0)
        self.req("DELETE",f"/documents/{k}/placements/{self.a}");self.assertEqual(self.compare("name:A.bin")["total"],0)
    def test_metadata_and_paging(self):
        for n in ["A.md","B.md","C.md"]:self.index(self.create(n,"正文"))
        self.compare("body:正文",1,1)
        self.req("PUT",f"/documents/{self.d}/tags",{"tags":["正文"]})
        self.compare("正文")
    def test_permission(self):
        u=self.sec.add_user("reader","synthetic-reader-123")
        from security import Denied
        with self.assertRaises(Denied):search(self.db,self.sec,u,self.lib,parse("正文"))
        self.sec.grant(u,self.lib,"reader");search(self.db,self.sec,u,self.lib,parse("正文"))
        self.sec.revoke_grant(u,self.lib)
        with self.assertRaises(Denied):search(self.db,self.sec,u,self.lib,parse("正文"))
    def test_dedup(self):
        k=self.create("A.md","正文");j=self.index(k)
        self.assertEqual(enqueue_index(self.q,k),j)
        self.assertIsNone(self.q.claim("w",["index_body"]))

    def test_ocr_whitespace_projection(self):
        from search_engine import search_body
        from search.index_engine import current
        k=self.create("A.md","知识 管理 EVA ARCHIVE")
        def src(c,key,lock=False):
            r=current(c,key,lock)
            return {**r,"ocr_engine":"synthetic-test"} if r and key==k else r
        self.assertEqual(search_body({"text":"知识 管理 EVA ARCHIVE"}),"知识 管理 EVA ARCHIVE")
        self.assertEqual(search_body({"text":"知识 管理\\n文档","ocr_engine":"test"}),"知识管理\\n文档")
        enqueue_index(self.q,k,src)
        self.assertEqual(run_once(self.q,"worker",{"index_body":handler(self.db,src)}),"SUCCEEDED")
        ast=parse("body:知识管理")
        ref=execute_query(self.db,self.sec,self.u,self.lib,ast,source=src)
        got=search(self.db,self.sec,self.u,self.lib,ast,source=src)
        self.assertEqual(ref["results"],got["results"])
        self.assertEqual(got["total"],1);self.assertEqual(got["indexed"],1)
        self.assertIn("知识 管理",got["results"][0]["snippet"])
