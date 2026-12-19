import unittest,tempfile,sys
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"persistence"))
from sqlalchemy import create_engine
from repository import Repository,configure,Conflict
from storage import LocalStorage,keypath
from engine import Transfer
from ranges import byte_range,read_range,Unsatisfiable
def h(data): return sha256(data).hexdigest()
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.url="sqlite:///"+str(self.root/"db.sqlite")
        self.e=create_engine(self.url); configure(self.e)
        self.r=Repository(self.e,LocalStorage(self.root/"cas"))
        self.l=self.r.library("L"); self.g=self.r.group(self.l,"G")
        self.t=Transfer(self.r,self.root/"staging")
    def tearDown(self): self.e.dispose(); self.tmp.cleanup()
    def start(self,data=b"abcdef",checksum=None):
        return self.t.start("owner",self.l,self.g,"file",len(data),checksum or h(data),3)
    def part(self,s,n,data): self.t.put_part("owner",s,n,data,h(data))
    def ready(self):
        s=self.start(); self.part(s,0,b"abc"); self.part(s,1,b"def"); return s
    def test_out_of_order(self):
        s=self.start(); self.part(s,1,b"def"); self.part(s,0,b"abc")
        self.assertEqual(self.r.read(self.t.complete("owner",s)),b"abcdef")
    def test_resume_restart(self):
        s=self.start(); self.part(s,0,b"abc")
        self.e.dispose(); self.e=create_engine(self.url); configure(self.e)
        self.r=Repository(self.e,LocalStorage(self.root/"cas")); self.t=Transfer(self.r,self.root/"staging")
        self.assertEqual([x["number"] for x in self.t.status("owner",s)["parts"]],[0])
        self.part(s,1,b"def"); self.assertEqual(self.r.read(self.t.complete("owner",s)),b"abcdef")
    def test_idempotent_part(self):
        s=self.start(); self.part(s,0,b"abc"); self.part(s,0,b"abc")
        self.assertEqual(len(self.t.status("owner",s)["parts"]),1)
        with self.assertRaises(Conflict): self.part(s,0,b"xyz")
    def test_idempotent_commit(self):
        s=self.ready(); self.assertEqual(self.t.complete("owner",s),self.t.complete("owner",s))
        self.assertEqual(len(self.r.list_group(self.g)),1)
    def test_missing(self):
        s=self.start(); self.part(s,1,b"def")
        with self.assertRaises(Conflict): self.t.complete("owner",s)
    def test_wrong_checksum(self):
        s=self.start()
        with self.assertRaises(ValueError): self.t.put_part("owner",s,0,b"abc",h(b"xyz"))
    def test_wrong_size_or_number(self):
        s=self.start()
        for n,d in [(0,b"a"),(-1,b"abc"),(2,b"abc")]:
            with self.assertRaises(ValueError): self.part(s,n,d)
    def test_whole_checksum(self):
        s=self.start(checksum=h(b"xxxxxx")); self.part(s,0,b"abc"); self.part(s,1,b"def")
        with self.assertRaises(ValueError): self.t.complete("owner",s)
        self.assertEqual(self.r.list_group(self.g),[])
    def test_owner_scope(self):
        s=self.ready()
        for fn,args in [(self.t.status,()),(self.t.complete,()),(self.t.abort,()),(self.t.put_part,(0,b"abc",h(b"abc")))]:
            with self.assertRaises(KeyError): fn("other",s,*args)
    def test_abort(self):
        s=self.ready(); self.t.abort("owner",s); self.t.abort("owner",s)
        with self.assertRaises(Conflict): self.t.complete("owner",s)
    def test_empty(self):
        s=self.start(b""); self.assertEqual(self.r.read(self.t.complete("owner",s)),b"")
    def test_rollback_retry(self):
        s=self.ready()
        with patch.object(self.r,"_create",side_effect=RuntimeError("injected")):
            with self.assertRaises(RuntimeError): self.t.complete("owner",s)
        self.assertEqual(self.t.status("owner",s)["state"],"OPEN")
        inv=self.t.reconcile(); self.assertIn(h(b"abcdef"),inv["unregistered"]); self.assertNotIn(h(b"abcdef"),inv["review_only"])
        self.assertEqual(self.r.read(self.t.complete("owner",s)),b"abcdef")
    def test_corrupt_part_and_repair(self):
        s=self.ready(); self.t._path(s,0).write_bytes(b"xxx")
        with self.assertRaises(IOError): self.t.complete("owner",s)
        self.part(s,0,b"abc"); self.assertEqual(self.r.read(self.t.complete("owner",s)),b"abcdef")
    def test_existing_corrupt_blob(self):
        s=self.ready(); target=self.r.storage.root/keypath(h(b"abcdef")); target.parent.mkdir(parents=True); target.write_bytes(b"bad")
        with self.assertRaises(IOError): self.t.complete("owner",s)
        self.assertEqual(target.read_bytes(),b"bad")
    def test_reconcile_missing_and_orphan(self):
        s=self.ready(); self.t.complete("owner",s)
        (self.r.storage.root/keypath(h(b"abcdef"))).unlink()
        k=self.r.storage.put(b"orphan")
        inv=self.t.reconcile(); self.assertIn(h(b"abcdef"),inv["missing"]); self.assertIn(k,inv["review_only"])
        self.assertEqual(self.r.storage.get(k),b"orphan")
    def test_ranges(self):
        self.assertEqual(byte_range(None,6),(0,6,200))
        self.assertEqual(byte_range("bytes=1-3",6),(1,4,206))
        self.assertEqual(byte_range("bytes=-2",6),(4,6,206))
        self.assertEqual(byte_range("bytes=3-",6),(3,6,206))
        self.assertEqual(byte_range("bytes=0-100",6),(0,6,206))
        for r in ["bytes=6-","bytes=3-1","bytes=-0","bytes=0-1,3-4","items=0-1"]:
            with self.assertRaises(Unsatisfiable): byte_range(r,6)
        s=self.ready(); self.t.complete("owner",s)
        self.assertEqual(b"".join(read_range(self.r.storage.root/keypath(h(b"abcdef")),1,4,2)),b"bcd")
    def test_large_stream(self):
        # 24 MiB synthetic data, 8 MiB per part; assembly reads 1 MiB blocks.
        data=b"x"*(8*1024*1024); checksum=sha256()
        for _ in range(3): checksum.update(data)
        s=self.t.start("owner",self.l,self.g,"large",3*len(data),checksum.hexdigest(),len(data))
        for n in range(3): self.part(s,n,data)
        self.t.complete("owner",s)
        self.assertEqual((self.r.storage.root/keypath(checksum.hexdigest())).stat().st_size,3*len(data))
    def test_http_flow_and_range(self):
        from fastapi.testclient import TestClient
        from transfer_api import create_app
        with TestClient(create_app(self.t,"owner")) as c:
            x=c.post("/uploads",json={"library_id":self.l,"group_id":self.g,"name":"file","size":6,"sha256":h(b"abcdef"),"part_size":3})
            self.assertEqual(x.status_code,201); sid=x.json()["id"]; base="/uploads/"+sid
            for n,data in enumerate([b"abc",b"def"]):
                self.assertEqual(c.put(base+"/parts/"+str(n),content=data,headers={"X-Content-SHA256":h(data)}).status_code,200)
            self.assertEqual(c.post(base+"/complete").status_code,200)
            x=c.get(base+"/content",headers={"Range":"bytes=1-3"})
            self.assertEqual((x.status_code,x.content,x.headers["content-range"]),(206,b"bcd","bytes 1-3/6"))
            self.assertEqual(x.headers["content-length"],"3")
            x=c.get(base+"/content",headers={"Range":"bytes=6-"})
            self.assertEqual((x.status_code,x.headers["content-range"]),(416,"bytes */6"))
            x=c.get(base+"/content",headers={"Range":"bytes=1-3","If-Range":'"stale"'})
            self.assertEqual((x.status_code,x.content),(200,b"abcdef"))
            x=c.get(base+"/content",headers={"Range":"bytes=-2","If-Range":'"'+h(b"abcdef")+'"'})
            self.assertEqual((x.status_code,x.content),(206,b"ef"))
    def test_http_oversized_part(self):
        from fastapi.testclient import TestClient
        from transfer_api import create_app
        sid=self.start()
        with TestClient(create_app(self.t,"owner")) as c:
            x=c.put("/uploads/"+sid+"/parts/0",content=b"abcd",headers={"X-Content-SHA256":h(b"abcd")})
            self.assertEqual(x.status_code,413)
            self.assertEqual(self.t.status("owner",sid)["parts"],[])
    def test_http_other_principal(self):
        from fastapi.testclient import TestClient
        from transfer_api import create_app
        sid=self.ready(); self.t.complete("owner",sid)
        with TestClient(create_app(self.t,"other")) as c:
            self.assertEqual(c.get("/uploads/"+sid+"/content").status_code,404)
if __name__=="__main__": unittest.main()
