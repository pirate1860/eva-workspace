import unittest,tempfile,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bootstrap import metadata as core_metadata
from server import initialize,build
from external_engine import Registry,metadata,root_fd,read_file
from security import Denied
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name)
        self.folder=self.base/"source";self.folder.mkdir()
        self.data=self.base/"data"
        self.u,self.lib,self.a,self.b,self.d=initialize(self.data,"owner","synthetic-password-123")
        self.app=build(self.data);self.db=self.app.state.db;self.sec=self.app.state.sec
        metadata.create_all(self.db)
        self.r=Registry(self.db,self.sec,[self.folder]);self.k=self.r.register(self.u,self.lib,self.folder)
    def tearDown(self):self.db.dispose();self.tmp.cleanup()
    def write(self,name="a.txt",text="数据库索引"): 
        f=self.folder/name;f.write_text(text,encoding="utf-8");return f
    def scan(self):return self.r.scan(self.u,self.k)
    def inv(self):return self.r.inventory(self.u,self.k)
    def test_register(self):
        self.assertEqual(self.r.register(self.u,self.lib,self.folder),self.k)
        with self.assertRaises(ValueError):self.r.register(self.u,self.lib,self.base)
    def test_search_unchanged(self):
        f=self.write();before=f.read_bytes();self.scan()
        self.assertEqual(len(self.r.search(self.u,self.k,"数据库")),1)
        self.assertEqual(f.read_bytes(),before)
        self.assertFalse((self.data/"objects"/"objects"/"sha256"/self.inv()[0]["sha256"][:2]/self.inv()[0]["sha256"][2:4]/self.inv()[0]["sha256"]).exists())
    def test_edit(self):
        f=self.write();self.scan();old=self.inv()[0];f.write_text("新正文");self.scan()
        new=self.inv()[0];self.assertEqual(new["id"],old["id"]);self.assertEqual(new["revision"],1)
        self.assertEqual(self.r.search(self.u,self.k,"数据库"),[])
    def test_rename(self):
        f=self.write();self.scan();old=self.inv()[0];f.rename(self.folder/"b.txt");self.scan()
        new=self.inv()[0];self.assertEqual(new["id"],old["id"]);self.assertEqual(new["relative_path"],"b.txt")
    def test_missing(self):
        f=self.write();self.scan();f.unlink();self.scan()
        self.assertEqual(self.inv()[0]["state"],"MISSING");self.assertEqual(self.r.search(self.u,self.k,"数据库"),[])
    def test_offline(self):
        self.write();self.scan();self.folder.rename(self.base/"offline")
        self.assertEqual(self.scan()["state"],"OFFLINE");self.assertEqual(self.inv()[0]["state"],"OFFLINE")
        (self.base/"offline").rename(self.folder);self.scan();self.assertEqual(self.inv()[0]["state"],"AVAILABLE")
    def test_root_replacement(self):
        self.write();self.scan();self.folder.rename(self.base/"old");self.folder.mkdir();self.write()
        self.assertEqual(self.scan()["state"],"OFFLINE")
    def test_symlinks(self):
        outside=self.base/"outside.txt";outside.write_text("secret")
        (self.folder/"link.txt").symlink_to(outside)
        (self.folder/"dirlink").symlink_to(self.base,target_is_directory=True)
        self.scan();self.assertEqual(self.inv(),[])
        with root_fd(str(self.folder)) as fd:
            for name in ["link.txt","dirlink/outside.txt"]:
                with self.assertRaises(OSError):read_file(fd,name)
            with self.assertRaises(ValueError):read_file(fd,"../outside.txt")
    def test_hardlink(self):
        outside=self.base/"outside.txt";outside.write_text("secret")
        os.link(outside,self.folder/"linked.txt");self.scan()
        self.assertEqual(self.r.search(self.u,self.k,"secret"),[])
    def test_permissions(self):
        u=self.sec.add_user("reader","synthetic-reader-123")
        with self.assertRaises(Denied):self.r.search(u,self.k,"x")
        self.sec.grant(u,self.lib,"reader");self.r.search(u,self.k,"x")
        with self.assertRaises(Denied):self.r.scan(u,self.k)
        self.sec.revoke_grant(u,self.lib)
        with self.assertRaises(Denied):self.r.inventory(u,self.k)
    def test_nested(self):
        (self.folder/"nested").mkdir();self.write("nested/a.txt");self.scan()
        self.assertEqual(self.inv()[0]["relative_path"],"nested/a.txt")
    def test_oversize(self):
        f=self.folder/"large.txt"
        with f.open("wb") as out:out.truncate(17*1024*1024)
        self.assertEqual(self.scan()["blocked"],1);self.assertEqual(self.inv(),[])
