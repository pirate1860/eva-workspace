import unittest,tempfile,sqlite3,hashlib,json,uuid
from pathlib import Path
from contextlib import closing
from server_system import init,make_app
from system_integrity import check
from system_backup import save,recover
from fastapi.testclient import TestClient
class Integrity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
    def tearDown(self):self.tmp.cleanup()
    def sql(self,stmt,args=()):
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c,c:c.execute(stmt,args)
    def batch(self):
        with TestClient(make_app(self.path)) as c:
            h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
            data=b"integrity fixture";sha=hashlib.sha256(data).hexdigest()
            r=c.post("/uploads",headers=h,json={"library_id":self.lib,"group_id":self.a,"name":"fixture.txt","size":len(data),"sha256":sha,"part_size":1024});r.raise_for_status();sid=r.json()["id"]
            r=c.put(f"/uploads/{sid}/parts/0",headers={**h,"X-Content-SHA256":sha},content=data);r.raise_for_status()
            r=c.post(f"/system/libraries/{self.lib}/staged-import",headers=h,json={"group_id":self.a,"request_id":uuid.uuid4().hex,"files":[{"session_id":sid,"path":["fixture.txt"]}]});r.raise_for_status()
            return r.json()["documents"][0]["document_id"]
    def test_readonly(self):
        before=hashlib.sha256((self.path/"eva.sqlite").read_bytes()).hexdigest()
        self.assertTrue(check(self.path)["ok"])
        self.assertEqual(before,hashlib.sha256((self.path/"eva.sqlite").read_bytes()).hexdigest())
    def test_corrupt_object(self):
        f=next((self.path/"objects").glob("objects/sha256/*/*/*"));f.write_bytes(b"damaged")
        self.assertFalse(check(self.path)["ok"])
        dest=self.path.parent/"backup"
        with self.assertRaises(ValueError):save(self.path,dest)
        self.assertFalse(dest.exists())
    def test_orphan_warning(self):
        data=b"orphan";sha=hashlib.sha256(data).hexdigest()
        f=self.path/"objects"/"objects"/"sha256"/sha[:2]/sha[2:4]/sha;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
        r=check(self.path);self.assertTrue(r["ok"]);self.assertTrue(any(sha in x for x in r["warnings"]));self.assertTrue(f.exists())
    def test_receipt_corruption(self):
        self.batch();self.assertTrue(check(self.path)["ok"])
        self.sql("UPDATE persistent_jobs SET result=? WHERE kind='batch_commit_receipt'",("{}",))
        r=check(self.path);self.assertFalse(r["ok"]);self.assertTrue(any("invalid job" in x for x in r["issues"]))
        with self.assertRaises(ValueError):save(self.path,self.path.parent/"backup")
    def test_receipt_survives_edit(self):
        k=self.batch()
        app=make_app(self.path)
        try:app.state.repo.edit(k,b"new version",0)
        finally:app.state.db.dispose()
        self.assertTrue(check(self.path)["ok"])
        snap=self.path.parent/"backup";dest=self.path.parent/"restored";save(self.path,snap);recover(snap,dest)
        self.assertTrue(check(dest)["ok"])
    def test_malformed_payload(self):
        self.batch();self.sql("UPDATE persistent_jobs SET payload=? WHERE kind='batch_commit_receipt'",("[]",))
        self.assertFalse(check(self.path)["ok"])
    def test_orphan_label_blocks_backup(self):
        self.sql("INSERT INTO named_versions(document_id,revision,name,note) VALUES(?,?,?,?)",(self.d,999,"orphan",""))
        with self.assertRaises(ValueError):save(self.path,self.path.parent/"backup")
