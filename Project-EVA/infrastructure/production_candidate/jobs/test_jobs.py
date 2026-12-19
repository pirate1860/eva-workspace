import unittest,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import create_engine,Table,Column,String,select,insert
from job_queue import Queue,metadata,jobs,Conflict,LostLease
from worker import run_once,PermanentError
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.url="sqlite:///"+str(Path(self.tmp.name)/"jobs.sqlite")
        self.db=create_engine(self.url,connect_args={"timeout":10})
        metadata.create_all(self.db);self.t=10000;self.q=Queue(self.db,lambda:self.t)
    def tearDown(self):self.db.dispose();self.tmp.cleanup()
    def enqueue(self,key="one",**kw):return self.q.enqueue(key,"extract",{"doc":"synthetic"},**kw)
    def claim(self):return self.q.claim("w",["extract"],100)
    def test_dedup(self):
        k=self.enqueue();self.assertEqual(k,self.enqueue())
        with self.assertRaises(Conflict):self.q.enqueue("one","extract",{"doc":"other"})
        with self.assertRaises(Conflict):self.enqueue(delay_ms=1)
    def test_priority_delay(self):
        low=self.enqueue("low");high=self.enqueue("high",priority=5);self.enqueue("future",priority=100,delay_ms=1000)
        self.assertEqual(self.claim()["id"],high);self.assertEqual(self.claim()["id"],low);self.assertIsNone(self.claim())
    def test_success_persistence(self):
        k=self.enqueue();r=self.claim();self.q.succeed(k,r["lease_token"],{"ok":True})
        db=create_engine(self.url)
        try:self.assertEqual(Queue(db).status(k)["state"],"SUCCEEDED")
        finally:db.dispose()
    def test_retry(self):
        k=self.enqueue();r=self.claim();self.q.fail(k,r["lease_token"])
        self.assertEqual(self.q.status(k)["state"],"RETRY_WAIT");self.assertIsNone(self.claim())
        self.t+=1000;self.assertEqual(self.claim()["attempt"],2)
    def test_exhaustion(self):
        k=self.enqueue(max_attempts=1);r=self.claim();self.q.fail(k,r["lease_token"])
        self.assertEqual(self.q.status(k)["state"],"FAILED")
    def test_lease_recovery_fencing(self):
        k=self.enqueue();r=self.claim();self.t+=100
        with self.assertRaises(LostLease):self.q.succeed(k,r["lease_token"],{})
        self.assertEqual(self.q.recover(),1);self.t+=1000;n=self.claim()
        self.assertNotEqual(n["lease_token"],r["lease_token"])
        with self.assertRaises(LostLease):self.q.fail(k,r["lease_token"])
        self.q.succeed(k,n["lease_token"],{})
    def test_heartbeat(self):
        k=self.enqueue();r=self.claim();self.t+=50;self.q.heartbeat(k,r["lease_token"],200)
        self.t+=100;self.assertEqual(self.q.recover(),0);self.q.succeed(k,r["lease_token"],{})
    def test_cancel(self):
        k=self.enqueue();self.q.cancel(k);self.q.cancel(k);self.assertIsNone(self.claim())
        k=self.enqueue("two");self.claim()
        with self.assertRaises(Conflict):self.q.cancel(k)
    def test_concurrent_claim(self):
        k=self.enqueue()
        def contender(i):
            db=create_engine(self.url,connect_args={"timeout":10})
            try:return Queue(db,lambda:self.t).claim(str(i),["extract"])
            finally:db.dispose()
        with ThreadPoolExecutor(max_workers=8) as ex:rs=list(ex.map(contender,range(8)))
        self.assertEqual(sum(r is not None for r in rs),1)
    def test_concurrent_enqueue(self):
        def contender(i):
            db=create_engine(self.url,connect_args={"timeout":10})
            try:return Queue(db,lambda:self.t).enqueue("same","extract",{})
            finally:db.dispose()
        with ThreadPoolExecutor(max_workers=8) as ex:rs=list(ex.map(contender,range(8)))
        self.assertEqual(len(set(rs)),1);self.assertEqual(len(self.q.history(rs[0])),1)
    def test_atomic_effect_rollback(self):
        from sqlalchemy import MetaData
        t=Table("effects",MetaData(),Column("id",String(36),primary_key=True));t.create(self.db)
        k=self.enqueue();r=self.claim()
        def bad(c,row):
            c.execute(insert(t).values(id=row["id"]));raise RuntimeError("injected")
        with self.assertRaises(RuntimeError):self.q.succeed(k,r["lease_token"],{},bad)
        with self.db.connect() as c:self.assertEqual(c.execute(select(t)).all(),[])
        self.assertEqual(self.q.status(k)["state"],"RUNNING")
        self.q.succeed(k,r["lease_token"],{},lambda c,row:c.execute(insert(t).values(id=row["id"])))
        with self.db.connect() as c:self.assertEqual(len(c.execute(select(t)).all()),1)
        with self.assertRaises(LostLease):self.q.succeed(k,r["lease_token"],{})
    def test_worker(self):
        self.enqueue();self.assertEqual(run_once(self.q,"w",{"extract":lambda x:({"ok":True},None)}),"SUCCEEDED")
    def test_permanent(self):
        k=self.enqueue()
        def bad(x):raise PermanentError()
        self.assertEqual(run_once(self.q,"w",{"extract":bad}),"FAILED")
    def test_worker_failure(self):
        k=self.enqueue()
        def bad(x):raise RuntimeError("sensitive details")
        self.assertEqual(run_once(self.q,"w",{"extract":bad}),"RETRY_WAIT")
        self.assertEqual(self.q.status(k)["error_code"],"handler_error")
    def test_kind_filter(self):
        self.enqueue();self.assertIsNone(self.q.claim("w",["ocr"]))
    def test_payload_bound(self):
        with self.assertRaises(ValueError):self.q.enqueue("large","extract","x"*70000)
