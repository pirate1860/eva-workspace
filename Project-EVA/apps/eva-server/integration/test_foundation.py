from contextlib import closing
import unittest,tempfile,sqlite3
from pathlib import Path
from unittest.mock import patch
from hashlib import sha256
from fastapi.testclient import TestClient
from server import initialize,build,components
from maintenance import backup,restore,verify,inventory
from schema_version import adopt
from schema import metadata
class Foundation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.path=self.root/"data"
        self.user,self.lib,self.a,self.b,self.doc=initialize(self.path,"owner","synthetic-password-123")
    def tearDown(self): self.tmp.cleanup()
    def login(self,c):
        r=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
        self.assertEqual(r.status_code,200,r.text)
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def test_inventory(self):
        self.assertTrue(inventory(self.path)["ok"])
    def test_corrupt_blob(self):
        f=next(x for x in (self.path/"objects").rglob("*") if x.is_file())
        f.write_bytes(b"corrupt")
        self.assertFalse(inventory(self.path)["ok"])
        with self.assertRaises(ValueError):backup(self.path,self.root/"bad")
        self.assertFalse((self.root/"bad").exists())
    def test_missing_blob(self):
        next(x for x in (self.path/"objects").rglob("*") if x.is_file()).unlink()
        self.assertFalse(inventory(self.path)["ok"])
    def test_backup_restore_resume(self):
        with TestClient(build(self.path)) as c:
            h=self.login(c)
            self.assertEqual(c.put(f"/documents/{self.doc}/content",headers=h,json={"text":"saved version","expected_revision":0}).status_code,200)
            self.assertEqual(c.post(f"/documents/{self.doc}/replicate",headers=h,json={"group_id":self.a}).status_code,200)
            r=c.post("/uploads",headers=h,json={"library_id":self.lib,"group_id":self.a,"name":"sample.bin","size":6,"part_size":3,"sha256":sha256(b"abcdef").hexdigest()})
            self.assertEqual(r.status_code,201,r.text);sid=r.json()["id"]
            self.assertEqual(c.put(f"/uploads/{sid}/parts/0",headers={**h,"X-Content-SHA256":sha256(b"abc").hexdigest()},content=b"abc").status_code,200)
        snap=self.root/"backup";dest=self.root/"restored"
        backup(self.path,snap);self.assertTrue(verify(snap)["ok"]);restore(snap,dest)
        with TestClient(build(dest)) as c:
            self.assertEqual(c.get("/libraries",headers=h).status_code,401)
            fresh=self.login(c)
            self.assertEqual(c.get(f"/documents/{self.doc}",headers=fresh).json()["text"],"saved version")
            details=c.get(f"/documents/{self.doc}/details",headers=fresh).json()
            self.assertEqual(len(details["versions"]),2);self.assertEqual(len(details["placements"]),2)
            self.assertEqual(c.put(f"/uploads/{sid}/parts/1",headers={**fresh,"X-Content-SHA256":sha256(b"def").hexdigest()},content=b"def").status_code,200)
            r=c.post(f"/uploads/{sid}/complete",headers=fresh);self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(c.get(f"/documents/{r.json()['document_id']}/content",headers=fresh).content,b"abcdef")
        self.assertTrue(inventory(dest)["ok"])
    def test_tampered_backup(self):
        snap=self.root/"backup";backup(self.path,snap)
        next(x for x in (snap/"objects").rglob("*") if x.is_file()).write_bytes(b"changed")
        with self.assertRaises(ValueError):restore(snap,self.root/"restored")
        self.assertFalse((self.root/"restored").exists())
    def test_no_overwrite_or_nested(self):
        with self.assertRaises(ValueError):backup(self.path,self.path/"backup")
        dest=self.root/"exists";dest.mkdir()
        with self.assertRaises(FileExistsError):backup(self.path,dest)
    def test_bootstrap_rollback_retry(self):
        from repository import Repository
        path=self.root/"failed"
        with patch.object(Repository,"_create",side_effect=RuntimeError("injected")):
            with self.assertRaises(RuntimeError):initialize(path,"owner","synthetic-password-123")
        with closing(sqlite3.connect(path/"eva.sqlite")) as c, c:
            for table in ("users","libraries","groups","library_grants","documents"):
                self.assertEqual(c.execute("SELECT count(*) FROM "+table).fetchone()[0],0)
        initialize(path,"owner","synthetic-password-123")
        self.assertTrue(inventory(path)["ok"])
    def test_legacy_adoption(self):
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c, c:
            for table in ("pdf_annotations","rule_runs","smart_rules","smart_groups","extracted_content","group_parents","document_tags","favorites","document_properties"):c.execute("DROP TABLE "+table)
            c.execute("PRAGMA user_version=0")
        with self.assertRaises(ValueError):build(self.path)
        adopt(self.path,metadata)
        with TestClient(build(self.path)) as c:self.assertEqual(c.get("/libraries",headers=self.login(c)).status_code,200)
    def test_unknown_version(self):
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c, c:c.execute("PRAGMA user_version=99")
        with self.assertRaises(ValueError):build(self.path)
    def test_schema_mismatch(self):
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c, c:c.execute("CREATE TABLE unexpected (id integer)")
        with self.assertRaises(ValueError):build(self.path)
    def test_invalid_document_state(self):
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c, c:c.execute("DELETE FROM placements WHERE document_id=?",(self.doc,))
        self.assertFalse(inventory(self.path)["ok"])
    def test_audit_new_endpoints(self):
        with TestClient(build(self.path)) as c:
            h=self.login(c)
            self.assertEqual(c.get(f"/documents/{self.doc}/details",headers=h).status_code,200)
            self.assertEqual(c.get(f"/libraries/{self.lib}/trash",headers=h).status_code,200)
        with closing(sqlite3.connect(self.path/"eva.sqlite")) as c, c:
            actions={x[0] for x in c.execute("SELECT action FROM audit_events")}
        self.assertTrue({"document_details","list_trash"}<=actions)
if __name__=="__main__":unittest.main()
