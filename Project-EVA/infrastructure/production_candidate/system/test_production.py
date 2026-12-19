import unittest,tempfile,sys,hashlib
from pathlib import Path
from unittest.mock import patch,Mock,MagicMock
from sqlalchemy import event,create_engine,select
from fastapi.testclient import TestClient
from production import config,application,initialize,exclusive,schema_gate
from server_system import init,make_app
from repository import Repository
from schema import docs,blobs
from cas_s3 import VerifiedS3
from botocore.stub import Stubber
from io import BytesIO
import boto3
class MemoryCAS:
    def __init__(self):self.data={}
    def put(self,data):
        key=hashlib.sha256(data).hexdigest();self.data[key]=bytes(data);return key
    def get(self,key):
        data=self.data[key]
        if hashlib.sha256(data).hexdigest()!=key:raise IOError("corrupt")
        return data
class Tests(unittest.TestCase):
    def env(self):
        return dict(EVA_PG_URL="postgresql+psycopg://eva:placeholder@localhost/eva_test_isolated",EVA_S3_ENDPOINT="https://s3.example.invalid",EVA_S3_BUCKET="eva-test",EVA_S3_PREFIX="eva-candidate/test")
    def test_config(self):
        self.assertEqual(config(self.env())[0].database,"eva_test_isolated")
        for k,v in [("EVA_PG_URL","sqlite:///test"),("EVA_PG_URL","postgresql+psycopg://localhost/production"),("EVA_S3_ENDPOINT","http://localhost"),("EVA_S3_ENDPOINT","https://user:pass@localhost"),("EVA_S3_PREFIX","eva-candidate/../bad")]:
            e=self.env();e[k]=v
            with self.assertRaises(ValueError):config(e)
    def test_lock_busy(self):
        db=MagicMock();c=db.connect.return_value.__enter__.return_value;c.execute.return_value.scalar_one.return_value=False
        with self.assertRaises(RuntimeError):
            with exclusive(db):self.fail("lock must fail closed")
    def test_lock_release(self):
        db=MagicMock();c=db.connect.return_value.__enter__.return_value;c.execute.return_value.scalar_one.return_value=True
        with self.assertRaises(ValueError):
            with exclusive(db):raise ValueError("injected")
        self.assertEqual(c.execute.call_count,2)
        self.assertIn("pg_advisory_unlock",str(c.execute.call_args.args[0]))
    def test_actual_unified_injected_components(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"local";u,lib,g,b,d=init(path,"owner","synthetic-password-123")
            old=make_app(path);db=old.state.db;oldrepo=old.state.repo;store=MemoryCAS()
            with db.connect() as c:
                for key, in c.execute(select(blobs.c.sha256)):store.put(oldrepo.storage.get(key))
            # Deliberately bypass PG-only gate for this SQLite integration fixture.
            statements=[]
            def record(conn,cursor,statement,params,ctx,many):statements.append(statement)
            event.listen(db,"before_cursor_execute",record)
            with patch("production.schema_gate"):
                a=application(db,store,path/"staging")
            self.assertFalse(any(x.lstrip().upper().startswith(("CREATE ","PRAGMA TABLE_INFO")) for x in statements))
            with TestClient(a) as c:
                token=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"];h={"Authorization":"Bearer "+token}
                r=c.post("/documents",headers=h,json={"library_id":lib,"group_id":g,"name":"candidate.txt","text":"EVA production adapter"})
                self.assertEqual(r.status_code,201,r.text);k=r.json()["id"]
                self.assertEqual(a.state.repo.read(k),b"EVA production adapter")
                self.assertEqual(c.post(f"/documents/{k}/extraction",headers=h).status_code,200)
                j=c.post(f"/system/documents/{k}/index",headers=h);self.assertEqual(j.status_code,200,j.text)
                from server_system import work_once
                self.assertEqual(work_once(a),"SUCCEEDED")
                r=c.post("/system/search",headers=h,json={"library_id":lib,"query":"body:adapter"})
                self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()["results"][0]["id"],k)
    def test_init_rollback_on_store_failure(self):
        from server_system import core_metadata
        with tempfile.TemporaryDirectory() as td:
            db=create_engine("sqlite:///"+str(Path(td)/"init.db"));core_metadata.create_all(db)
            store=Mock();store.put.side_effect=IOError("fault")
            with self.assertRaises(IOError):initialize(db,store,"owner","synthetic-password-123")
            from security import users
            with db.connect() as c:self.assertEqual(c.execute(select(users)).all(),[])
            db.dispose()

    def test_staged_upload_and_replay(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"local";u,lib,g,b,d=init(path,"owner","synthetic-password-123")
            old=make_app(path);db=old.state.db;store=MemoryCAS()
            with db.connect() as c:
                for key, in c.execute(select(blobs.c.sha256)):store.put(old.state.repo.storage.get(key))
            with patch("production.schema_gate"):a=application(db,store,path/"staging")
            data=b"multipart synthetic";sha=hashlib.sha256(data).hexdigest()
            from transfer_s3 import S3Transfer
            transfer=S3Transfer(a.state.repo,path/"staging",create_schema=False)
            sid=transfer.start(u,lib,g,"upload.txt",len(data),sha,part_size=8)
            for i in range(0,len(data),8):
                chunk=data[i:i+8];transfer.put_part(u,sid,i//8,chunk,hashlib.sha256(chunk).hexdigest())
            k=transfer.complete(u,sid);self.assertEqual(transfer.complete(u,sid),k)
            self.assertEqual(a.state.repo.read(k),data)
            db.dispose()

    def test_non_pg_gate_rejected(self):
        db=create_engine("sqlite://")
        with db.connect() as c:
            with self.assertRaises(RuntimeError):schema_gate(c)
        db.dispose()
