import unittest,tempfile,hashlib,uuid
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from sqlalchemy import event,select
from engine import sessions
from system_backup import save,recover
class Staged(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path,automation=True,start_worker=False)
        self.c=TestClient(self.app);self.c.__enter__();self.h=self.login()
        self.url=f"/system/libraries/{self.lib}/staged-import"
    def tearDown(self):self.c.__exit__(None,None,None);self.tmp.cleanup()
    def login(self,n="owner",pw="synthetic-password-123"):
        r=self.c.post("/auth/login",json={"username":n,"password":pw});self.assertEqual(r.status_code,200)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,body=None,code=200,h=None):
        r=self.c.request(m,url,json=body,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def stage(self,name,data,complete=True):
        sha=lambda x:hashlib.sha256(x).hexdigest()
        s=self.req("POST","/uploads",{"library_id":self.lib,"group_id":self.a,"name":name,"size":len(data),"sha256":sha(data),"part_size":1048576},201)["id"]
        if complete:
            for i in range(0,len(data),1048576):
                chunk=data[i:i+1048576]
                r=self.c.put(f"/uploads/{s}/parts/{i//1048576}",headers={**self.h,"X-Content-SHA256":sha(chunk)},content=chunk);self.assertEqual(r.status_code,200,r.text)
        return s
    def batch(self,*entries):
        return {"group_id":self.a,"request_id":uuid.uuid4().hex,"files":[{"session_id":s,"path":path} for s,path in entries]}
    def test_large_batch_and_replay(self):
        data=b"x"*(3*1024*1024+17)
        a=self.stage("large.bin",data);b=self.stage("note.md","研究资料".encode())
        x=self.batch((a,["folder","large.bin"]),(b,["folder","note.md"]))
        r=self.req("POST",self.url,x)
        self.assertEqual(r["bytes"],len(data)+len("研究资料".encode()))
        self.assertEqual(self.req("POST",self.url,x),r)
        self.assertEqual(self.app.state.repo.read(r["documents"][0]["document_id"]),data)
        self.assertEqual(self.req("POST",f"/uploads/{a}/complete")["document_id"],r["documents"][0]["document_id"])
        self.assertEqual(r["created_groups"],1)
        x["files"][0]["path"]=["different","large.bin"]
        self.req("POST",self.url,x,409)
    def test_missing_parts_atomic(self):
        a=self.stage("a.txt",b"one");b=self.stage("b.txt",b"two",False)
        x=self.batch((a,["folder","a.txt"]),(b,["folder","b.txt"]))
        old=self.req("GET",f"/libraries/{self.lib}/tree")
        self.req("POST",self.url,x,409)
        self.assertEqual(self.req("GET",f"/libraries/{self.lib}/tree"),old)
        with self.app.state.db.connect() as c:self.assertEqual(set(c.execute(select(sessions.c.state)).scalars()),{"OPEN"})
        self.assertIsNone(work_once(self.app))
    def test_corrupt_part(self):
        a=self.stage("a.txt",b"one")
        (self.path/"staging"/a/"0").write_bytes(b"bad")
        self.req("POST",self.url,self.batch((a,["a.txt"])),503)
    def test_rollback_and_retry(self):
        a=self.stage("a.txt",b"one");x=self.batch((a,["folder","a.txt"]))
        db=self.app.state.db
        def fault(conn,cursor,statement,params,ctx,many):
            if statement.startswith("INSERT INTO placements"):raise RuntimeError("fault")
        event.listen(db,"before_cursor_execute",fault)
        try:
            with self.assertRaises(RuntimeError):self.req("POST",self.url,x)
        finally:event.remove(db,"before_cursor_execute",fault)
        self.assertEqual(self.req("POST",self.url,x)["created_groups"],1)
    def test_session_ownership(self):
        a=self.stage("a.txt",b"one")
        sec=self.app.state.sec;u=sec.add_user("editor","synthetic-editor-123");sec.grant(u,self.lib,"editor")
        h=self.login("editor","synthetic-editor-123")
        self.req("POST",self.url,self.batch((a,["a.txt"])),404,h=h)
    def test_restore_receipt(self):
        a=self.stage("a.txt",b"one");x=self.batch((a,["a.txt"]))
        result=self.req("POST",self.url,x)
        self.c.__exit__(None,None,None)
        snap=self.path.parent/"snap";dest=self.path.parent/"restored";save(self.path,snap);recover(snap,dest)
        self.app=make_app(dest);self.c=TestClient(self.app);self.c.__enter__();self.h=self.login()
        self.assertEqual(self.req("POST",self.url,x),result)
    def test_duplicate_session_rejected(self):
        a=self.stage("a.txt",b"one")
        self.req("POST",self.url,self.batch((a,["a.txt"]),(a,["folder","a.txt"])),400)

    def test_stream_export(self):
        import zipfile,io,json
        data=b"z"*(5*1024*1024+13)
        a=self.stage("large.bin",data);result=self.req("POST",self.url,self.batch((a,["folder","large.bin"])))
        r=self.c.get(f"/system/libraries/{self.lib}/stream-export",headers=self.h)
        self.assertEqual(r.status_code,200)
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            self.assertIsNone(z.testzip())
            m=json.loads(z.read("MANIFEST.json"))
            entry=next(x for x in m["placements"] if x["id"]==result["documents"][0]["document_id"])
            self.assertEqual(z.read(entry["archive_path"]),data)
        self.assertEqual(self.c.get(f"/system/libraries/{self.lib}/stream-export").status_code,401)
