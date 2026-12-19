import unittest,tempfile,base64,hashlib,io,json,zipfile
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import event
from server_system import init,make_app,work_once
class Exchange(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path,automation=True,start_worker=False)
        self.c=TestClient(self.app);self.c.__enter__()
        self.h=self.login()
        self.url=f"/system/libraries/{self.lib}/batch-import"
        self.export=f"/system/libraries/{self.lib}/original-export"
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,name="owner",pw="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":name,"password":pw});self.assertEqual(r.status_code,200,r.text)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def entry(self,path,data=b"hello"):
        return {"path":path,"data_base64":base64.b64encode(data).decode(),"sha256":hashlib.sha256(data).hexdigest()}
    def batch(self,files,h=None,group=None):
        return self.c.post(self.url,headers=self.h if h is None else h,json={"group_id":group or self.a,"files":files})
    def tree(self):return self.c.get(f"/libraries/{self.lib}/tree",headers=self.h).json()
    def test_nested_import_export(self):
        data="档案索引研究".encode()
        r=self.batch([self.entry(["研究","2026","档案.txt"],data),self.entry(["研究","说明.md"],b"notes")])
        self.assertEqual(r.status_code,201,r.text);self.assertEqual(r.json()["created_groups"],2)
        k=r.json()["documents"][0]["document_id"]
        self.assertEqual(self.c.post(f"/documents/{k}/replicate",headers=self.h,json={"group_id":self.b}).status_code,200)
        for _ in range(10):
            if work_once(self.app) is None:break
        q=self.c.post("/search",headers=self.h,json={"library_id":self.lib,"query":"body:档案索引"}).json()
        self.assertEqual(q["total"],1)
        r=self.c.get(self.export,headers=self.h);self.assertEqual(r.status_code,200,r.text[:200])
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            self.assertIsNone(z.testzip())
            m=json.loads(z.read("MANIFEST.json"));items=[x for x in m["placements"] if x["id"]==k]
            self.assertEqual(len(items),2)
            for x in items:self.assertEqual(hashlib.sha256(z.read(x["archive_path"])).hexdigest(),x["sha256"])
            self.assertEqual(len(z.namelist()),len(set(z.namelist())))
    def test_reject_unsafe_and_collision(self):
        old=self.tree()
        for files in [[self.entry(["..","a"])],[self.entry(["A"]),self.entry(["a"])],[self.entry(["A"]),self.entry(["A","b"])],[self.entry(["A","x"]),self.entry(["a","y"])]]:
            self.assertEqual(self.batch(files).status_code,400)
        self.assertEqual(self.tree(),old)
    def test_checksum(self):
        x=self.entry(["a"]);x["sha256"]="0"*64
        self.assertEqual(self.batch([x]).status_code,400)
    def test_rollback(self):
        old=self.tree();db=self.app.state.db
        def fail(conn,cursor,statement,parameters,context,executemany):
            if statement.startswith("INSERT INTO placements"):raise RuntimeError("injected")
        event.listen(db,"before_cursor_execute",fail)
        try:
            with self.assertRaises(RuntimeError):self.batch([self.entry(["folder","file.txt"])])
        finally:event.remove(db,"before_cursor_execute",fail)
        self.assertEqual(self.tree(),old)
        from jobs.job_queue import jobs
        from sqlalchemy import select
        with db.connect() as c:self.assertEqual(c.execute(select(jobs)).all(),[])
    def test_permissions(self):
        sec=self.app.state.sec;u=sec.add_user("reader","synthetic-reader-123");h=self.login("reader","synthetic-reader-123")
        self.assertEqual(self.c.get(self.export,headers=h).status_code,404)
        sec.grant(u,self.lib,"reader")
        self.assertEqual(self.c.get(self.export,headers=h).status_code,200)
        self.assertEqual(self.batch([self.entry(["a"])],h=h).status_code,404)
    def test_limit(self):
        self.assertEqual(self.batch([self.entry(["big"],b"x"*(2*1024*1024+1))]).status_code,400)
