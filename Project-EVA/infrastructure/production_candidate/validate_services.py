"""Opt-in service validation; never run against an existing application database."""
import os,sys,uuid,json,shutil,importlib.util
from sqlalchemy import create_engine,inspect,select
from sqlalchemy.engine import make_url
from alembic.config import Config
from alembic import command
from pathlib import Path
from bootstrap import metadata
from repository import Repository,Conflict
from cas_s3 import VerifiedS3
from jobs.job_queue import metadata as job_metadata
from search.index_engine import metadata as search_metadata
from ocr.ocr_engine import metadata as ocr_metadata
from external.external_engine import metadata as external_metadata
from documents.advanced import metadata as advanced_metadata
import boto3
def diagnose():
    return {"postgres_binary":bool(shutil.which("postgres")),"psycopg":bool(importlib.util.find_spec("psycopg")),"alembic":bool(importlib.util.find_spec("alembic")),"boto3":bool(importlib.util.find_spec("boto3")),"pg_configured":bool(os.getenv("EVA_PG_URL")),"s3_configured":bool(os.getenv("EVA_S3_BUCKET") and os.getenv("EVA_S3_ENDPOINT"))}
def main():
    if sys.argv[1:]==["diagnose"]:print(json.dumps(diagnose()));return
    if sys.argv[1:]!=["validate-empty-test-services"]:raise SystemExit("Use diagnose or validate-empty-test-services")
    if os.getenv("EVA_CONFIRM_DISPOSABLE")!="YES":raise SystemExit("Explicit disposable environment confirmation required")
    url=make_url(os.environ["EVA_PG_URL"])
    if url.drivername!="postgresql+psycopg" or not (url.database or "").startswith("eva_test_"):raise SystemExit("Dedicated eva_test_* PostgreSQL database required")
    endpoint=os.environ["EVA_S3_ENDPOINT"]
    if not endpoint.startswith("https://"):raise SystemExit("HTTPS endpoint required")
    bucket=os.environ["EVA_S3_BUCKET"]
    prefix="eva-validation/"+uuid.uuid4().hex
    engine=create_engine(url)
    try:
        with engine.connect() as c:
            if inspect(c).get_table_names() or inspect(c).get_view_names():raise SystemExit("Database must be empty")
        command.upgrade(Config(str(Path(__file__).with_name("alembic.ini"))),"head")
        with engine.connect() as c:
            assert set(inspect(c).get_table_names())==set(metadata.tables)|set(job_metadata.tables)|set(search_metadata.tables)|set(ocr_metadata.tables)|set(external_metadata.tables)|set(advanced_metadata.tables)|{"alembic_version"}
        storage=VerifiedS3(boto3.client("s3",endpoint_url=endpoint),bucket,prefix)
        repo=Repository(engine,storage)
        lib=repo.library("synthetic test");a=repo.group(lib,"a");b=repo.group(lib,"b")
        data=b"EVA synthetic validation";k=repo.create(lib,a,"sample.txt",data)
        repo.replicate(k,b);assert repo.read(k)==data
        other=repo.duplicate(k,b);assert other!=k and repo.read(other)==data
        assert repo.edit(k,b"new synthetic revision",0)==1
        assert repo.read(other)==data
        try:repo.edit(k,b"stale synthetic revision",0)
        except Conflict:pass
        else:raise AssertionError("stale edit accepted")
        assert repo.read(k)==b"new synthetic revision"
        print(json.dumps({"status":"PASS","scope":"migration and repository smoke","s3_prefix":prefix,"note":"synthetic test objects/database retained; no automatic deletion"}))
    finally:engine.dispose()
if __name__=="__main__":main()
