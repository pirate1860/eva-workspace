import unittest,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bootstrap import metadata as core
from server import initialize,build
from repository import Repository,Conflict
from storage import LocalStorage
from advanced import Advanced,metadata,encode,values
from security import Denied
from sqlalchemy import event
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)
        self.u,self.lib,self.a,self.b,self.d=initialize(self.path,"owner","synthetic-password-123")
        self.app=build(self.path);self.db=self.app.state.db;self.sec=self.app.state.sec
        self.repo=Repository(self.db,LocalStorage(self.path/"objects"))
        metadata.create_all(self.db);self.x=Advanced(self.db,self.repo,self.sec)
        self.k=self.repo.create(self.lib,self.a,"test.txt",b"first")
        self.f=self.x.define(self.u,self.lib,"Status","text")
    def tearDown(self):self.db.dispose();self.tmp.cleanup()
    def apply(self,v,keys=None):
        keys=keys or [self.k];p=self.x.preview(self.u,self.f,keys,v)
        return self.x.apply(self.u,self.f,keys,v,p["digest"])
    def test_types(self):
        for kind,v in [("text","中文"),("number",3.5),("boolean",False),("date","2026-12-14")]:encode(kind,v)
        for kind,v in [("text",3),("number",True),("number",float("nan")),("date","2026-02-30"),("boolean",1),("text",chr(0))]:
            with self.assertRaises(ValueError):encode(kind,v)
    def test_batch(self):
        self.assertEqual(self.apply("ready",[self.k,self.d]),2)
        self.assertEqual(self.x.read(self.u,self.d)[self.f],"ready")
        self.assertEqual(self.apply("ready"),0)
        self.assertEqual(self.apply(None),1);self.assertEqual(self.x.read(self.u,self.k),{})
    def test_stale(self):
        p=self.x.preview(self.u,self.f,[self.k],"new")
        self.apply("different")
        with self.assertRaises(Conflict):self.x.apply(self.u,self.f,[self.k],"new",p["digest"])
    def test_aba(self):
        p=self.x.preview(self.u,self.f,[self.k],"new")
        self.apply("different");self.apply(None)
        with self.assertRaises(Conflict):self.x.apply(self.u,self.f,[self.k],"new",p["digest"])
    def test_content_conflict(self):
        p=self.x.preview(self.u,self.f,[self.k],"new");self.repo.edit(self.k,b"second",0)
        with self.assertRaises(Conflict):self.x.apply(self.u,self.f,[self.k],"new",p["digest"])
    def test_atomic_rollback(self):
        p=self.x.preview(self.u,self.f,[self.k,self.d],"new");n=[0]
        def fail(conn,cursor,statement,parameters,context,executemany):
            if statement.startswith("INSERT INTO custom_values"):
                n[0]+=1
                if n[0]==2:raise RuntimeError("injected")
        event.listen(self.db,"before_cursor_execute",fail)
        try:
            with self.assertRaises(RuntimeError):self.x.apply(self.u,self.f,[self.k,self.d],"new",p["digest"])
        finally:event.remove(self.db,"before_cursor_execute",fail)
        self.assertEqual(self.x.read(self.u,self.k),{});self.assertEqual(self.x.read(self.u,self.d),{})
    def test_named_restore(self):
        self.x.name_version(self.u,self.k,0,"Baseline","note");self.repo.edit(self.k,b"second",0)
        self.assertEqual(self.x.restore_version(self.u,self.k,0,1),2)
        self.assertEqual(self.repo.read(self.k),b"first");self.assertEqual(self.repo.read(self.k,1),b"second")
        self.assertEqual(self.x.history(self.u,self.k)[0]["name"],"Baseline")
        self.assertEqual(len(self.x.history(self.u,self.k)),3)
    def test_stale_restore(self):
        self.repo.edit(self.k,b"second",0)
        with self.assertRaises(Conflict):self.x.restore_version(self.u,self.k,0,0)
    def test_permissions(self):
        u=self.sec.add_user("reader","synthetic-reader-123");self.sec.grant(u,self.lib,"reader")
        self.x.read(u,self.k)
        with self.assertRaises(Denied):self.x.preview(u,self.f,[self.k],"x")
        with self.assertRaises(Denied):self.x.restore_version(u,self.k,0,0)
    def test_cross_library(self):
        lib=self.repo.library("other");g=self.repo.group(lib,"other");k=self.repo.create(lib,g,"other.txt",b"other")
        with self.assertRaises(KeyError):self.x.preview(self.u,self.f,[self.k,k],"x")
    def test_replicant(self):
        self.repo.replicate(self.k,self.b);self.apply("shared")
        self.assertEqual(self.x.read(self.u,self.k)[self.f],"shared")
        other=self.repo.duplicate(self.k,self.b);self.assertEqual(self.x.read(self.u,other),{})
    def test_revocation(self):
        p=self.x.preview(self.u,self.f,[self.k],"x");self.sec.revoke_grant(self.u,self.lib)
        with self.assertRaises(Denied):self.x.apply(self.u,self.f,[self.k],"x",p["digest"])
