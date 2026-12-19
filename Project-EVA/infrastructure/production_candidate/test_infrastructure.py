import unittest,tempfile,hashlib,base64,json
from io import BytesIO
from pathlib import Path
import boto3
from botocore.stub import Stubber
from botocore.response import StreamingBody
from sqlalchemy import create_engine,select,event
from sqlalchemy.schema import CreateTable,CreateIndex
from sqlalchemy.dialects import postgresql
from bootstrap import metadata
from repository import Repository,configure
from engine import sessions
from cas_s3 import VerifiedS3,digest
from transfer_s3 import S3Transfer
class S3(unittest.TestCase):
    def setUp(self):
        self.client=boto3.client("s3",region_name="us-east-1",aws_access_key_id="synthetic",aws_secret_access_key="synthetic")
        self.store=VerifiedS3(self.client,"test-bucket","test-prefix")
        self.stub=Stubber(self.client);self.stub.activate()
        self.data=b"synthetic";self.d=digest(self.data);self.key=self.store.key(self.d)
    def tearDown(self):self.stub.assert_no_pending_responses();self.stub.deactivate()
    def put_params(self):
        return dict(Bucket="test-bucket",Key=self.key,Body=self.data,IfNoneMatch="*",ChecksumSHA256=base64.b64encode(bytes.fromhex(self.d)).decode())
    def get_response(self,data):
        self.stub.add_response("get_object",{"Body":StreamingBody(BytesIO(data),len(data)),"ContentLength":len(data)},{"Bucket":"test-bucket","Key":self.key})
    def test_conditional_create(self):
        self.stub.add_response("put_object",{},self.put_params());self.get_response(self.data)
        self.assertEqual(self.store.put(self.data),self.d)
    def test_existing(self):
        self.stub.add_client_error("put_object","PreconditionFailed",http_status_code=412,expected_params=self.put_params());self.get_response(self.data)
        self.assertEqual(self.store.put(self.data),self.d)
    def test_corruption(self):
        self.get_response(b"corrupted")
        with self.assertRaises(IOError):self.store.get(self.d)
    def test_other_error(self):
        from botocore.exceptions import ClientError
        self.stub.add_client_error("put_object","AccessDenied",http_status_code=403,expected_params=self.put_params())
        with self.assertRaises(ClientError):self.store.put(self.data)
    def test_invalid_digest(self):
        with self.assertRaises(ValueError):self.store.get("../wrong")
class FakeCAS:
    def __init__(self):self.data={}
    def put(self,data):
        d=digest(data);self.data[d]=data;return d
    def get(self,d):return self.data[d]
class TransferTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=create_engine("sqlite:///"+str(Path(self.tmp.name)/"test.sqlite"));configure(self.db)
        self.store=FakeCAS();self.repo=Repository(self.db,self.store);self.transfer=S3Transfer(self.repo,Path(self.tmp.name)/"staging")
        self.lib=self.repo.library("synthetic");self.g=self.repo.group(self.lib,"group")
        self.data=b"abcdef";self.sid=self.transfer.start("user",self.lib,self.g,"file.txt",6,digest(self.data),3)
        for n,p in enumerate([b"abc",b"def"]):self.transfer.put_part("user",self.sid,n,p,digest(p))
    def tearDown(self):self.db.dispose();self.tmp.cleanup()
    def test_commit_replay(self):
        k=self.transfer.complete("user",self.sid)
        self.assertEqual(self.repo.read(k),self.data);self.assertEqual(self.transfer.complete("user",self.sid),k)
    def test_bad_part(self):
        self.transfer._path(self.sid,0).write_bytes(b"bad")
        with self.assertRaises(IOError):self.transfer.complete("user",self.sid)
        self.assertEqual(self.store.data,{})
    def test_commit_failure_retry(self):
        def fail(conn,cursor,statement,parameters,context,executemany):
            if statement.startswith("UPDATE upload_sessions"):raise RuntimeError("injected")
        event.listen(self.db,"before_cursor_execute",fail)
        try:
            with self.assertRaises(RuntimeError):self.transfer.complete("user",self.sid)
        finally:event.remove(self.db,"before_cursor_execute",fail)
        self.assertEqual(self.transfer.status("user",self.sid)["state"],"OPEN")
        self.assertEqual(self.store.get(digest(self.data)),self.data)
        self.assertEqual(self.repo.read(self.transfer.complete("user",self.sid)),self.data)
class Baseline(unittest.TestCase):
    def test_schema_frozen(self):
        d=postgresql.dialect()
        expected=[str(CreateTable(t).compile(dialect=d)).strip() for t in metadata.sorted_tables]
        expected += [str(CreateIndex(i).compile(dialect=d)) for t in metadata.sorted_tables for i in sorted(t.indexes,key=lambda i:i.name)]
        self.assertEqual(expected,json.loads(Path(__file__).with_name("baseline.json").read_text()))
