import unittest,tempfile
from pathlib import Path
from sqlalchemy import create_engine,select,func
from sqlalchemy.exc import IntegrityError
from fastapi.testclient import TestClient
from repository import Repository,configure,Conflict
from storage import LocalStorage,digest
from schema import docs,blobs,versions
from api import create_app
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.url="sqlite:///"+str(Path(self.tmp.name)/"db.sqlite")
        self.engine=create_engine(self.url)
        configure(self.engine)
        self.s=LocalStorage(Path(self.tmp.name)/"files")
        self.r=Repository(self.engine,self.s)
        self.l=self.r.library("L1"); self.l2=self.r.library("L2")
        self.a=self.r.group(self.l,"A"); self.b=self.r.group(self.l,"B"); self.c=self.r.group(self.l2,"C")
        self.d=self.r.create(self.l,self.a,"Example",b"alpha")
    def tearDown(self):
        self.engine.dispose(); self.tmp.cleanup()
    def count(self,table):
        with self.engine.connect() as c: return c.execute(select(func.count()).select_from(table)).scalar_one()
    def test_restart(self):
        self.engine.dispose(); self.engine=create_engine(self.url); configure(self.engine)
        self.assertEqual(Repository(self.engine,self.s).read(self.d),b"alpha")
    def test_replicate(self):
        self.r.replicate(self.d,self.b); self.r.replicate(self.d,self.b)
        self.assertEqual(self.r.list_group(self.b),[self.d])
        self.assertEqual(self.count(docs),1)
    def test_cross_library(self):
        with self.assertRaises(IntegrityError): self.r.replicate(self.d,self.c)
        self.assertEqual(self.r.list_group(self.c),[])
    def test_rollback_create(self):
        with self.assertRaises(IntegrityError): self.r.create(self.l,self.c,"bad",b"unreferenced")
        self.assertEqual(self.count(docs),1); self.assertEqual(self.count(blobs),1)
        self.assertEqual(self.s.get(digest(b"unreferenced")),b"unreferenced")
    def test_duplicate(self):
        k=self.r.duplicate(self.d,self.c)
        self.assertNotEqual(k,self.d); self.assertEqual(self.count(blobs),1)
        self.r.edit(k,b"beta",0); self.assertEqual(self.r.read(self.d),b"alpha")
    def test_versions(self):
        self.assertEqual(self.r.edit(self.d,b"beta",0),1)
        self.assertEqual(self.r.read(self.d,0),b"alpha")
        self.assertEqual(self.r.read(self.d),b"beta")
    def test_conflict(self):
        self.r.edit(self.d,b"beta",0)
        with self.assertRaises(Conflict): self.r.edit(self.d,b"gamma",0)
        self.assertEqual(self.count(versions),2); self.assertEqual(self.count(blobs),2)
    def test_noop(self):
        self.assertEqual(self.r.edit(self.d,b"alpha",0),0); self.assertEqual(self.count(versions),1)
    def test_remove_restore(self):
        self.r.replicate(self.d,self.b); self.r.remove(self.d,self.a)
        self.assertFalse(self.r.info(self.d)["trashed"])
        self.r.remove(self.d,self.b); self.assertTrue(self.r.info(self.d)["trashed"])
        with self.assertRaises(KeyError): self.r.read(self.d)
        self.r.restore(self.d,self.a); self.assertEqual(self.r.read(self.d),b"alpha")
    def test_restore_constraint(self):
        self.r.remove(self.d,self.a)
        with self.assertRaises(IntegrityError): self.r.restore(self.d,self.c)
        self.assertTrue(self.r.info(self.d)["trashed"])
    def test_corruption(self):
        from storage import keypath
        (self.s.root/keypath(digest(b"alpha"))).write_bytes(b"damaged")
        with self.assertRaises(IOError): self.r.read(self.d)
    def test_storage_failure(self):
        from unittest.mock import patch
        with patch.object(self.s,"put",side_effect=IOError("unavailable")):
            with self.assertRaises(IOError): self.r.edit(self.d,b"beta",0)
        self.assertEqual(self.r.info(self.d)["revision"],0)
    def test_api_flow(self):
        with TestClient(create_app(self.r)) as c:
            x=c.post("/documents",json={"library_id":self.l,"group_id":self.a,"name":"New","text":"中文"})
            self.assertEqual(x.status_code,201); k=x.json()["id"]
            self.assertEqual(c.get("/documents/"+k).json()["text"],"中文")
            self.assertEqual(c.post("/documents/"+k+"/replicate",json={"group_id":self.b}).status_code,200)
            self.assertEqual(c.put("/documents/"+k+"/content",json={"text":"changed","expected_revision":0}).json()["revision"],1)
            self.assertEqual(c.put("/documents/"+k+"/content",json={"text":"stale","expected_revision":0}).status_code,409)
            self.assertEqual(c.post("/documents/"+k+"/duplicate",json={"group_id":self.c}).status_code,201)
            self.assertEqual(c.delete("/documents/"+k+"/placements/"+self.a).status_code,200)
            self.assertEqual(c.delete("/documents/"+k+"/placements/"+self.b).status_code,200)
            self.assertEqual(c.get("/documents/"+k).status_code,404)
            self.assertEqual(c.post("/documents/"+k+"/restore",json={"group_id":self.a}).status_code,200)
    def test_openapi(self):
        with TestClient(create_app(self.r)) as c:
            self.assertIn("/documents/{id}/content",c.get("/openapi.json").json()["paths"])
    def test_s3_stub(self):
        from boto3 import client
        from botocore.stub import Stubber
        from botocore.response import StreamingBody
        from io import BytesIO
        from storage import S3Storage,keypath
        s=client("s3",region_name="us-east-1",aws_access_key_id="test",aws_secret_access_key="test")
        data=b"sample"; key=digest(data); params={"Bucket":"eva-test","Key":keypath(key)}
        with Stubber(s) as stub:
            stub.add_response("put_object",{},dict(params,Body=data))
            stub.add_response("get_object",{"Body":StreamingBody(BytesIO(data),len(data))},params)
            self.assertEqual(S3Storage(s,"eva-test").put(data),key)
            stub.assert_no_pending_responses()
if __name__=="__main__": unittest.main()
