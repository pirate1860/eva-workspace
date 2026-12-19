"""Opt-in real PG test after migrating a dedicated disposable database."""
import os,uuid
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import create_engine,inspect
from sqlalchemy.engine import make_url
from job_queue import Queue,LostLease,metadata
def main():
    if os.getenv("EVA_CONFIRM_DISPOSABLE")!="YES":raise SystemExit("Explicit disposable confirmation required")
    url=make_url(os.environ["EVA_PG_URL"])
    if url.drivername!="postgresql+psycopg" or not (url.database or "").startswith("eva_test_"):raise SystemExit("Dedicated eva_test_* database required")
    engine=create_engine(url)
    try:
        if not set(metadata.tables)<=set(inspect(engine).get_table_names()):raise SystemExit("Apply migrations first")
        q=Queue(engine);kind="test-"+uuid.uuid4().hex;k=q.enqueue(kind,kind,{"synthetic":True})
        with ThreadPoolExecutor(max_workers=8) as ex:
            rows=list(ex.map(lambda i:q.claim(str(i),[kind],60000),range(8)))
        assert sum(r is not None for r in rows)==1
        row=next(r for r in rows if r)
        q.succeed(k,row["lease_token"],{"ok":True})
        assert q.status(k)["state"]=="SUCCEEDED"
        print("PASS: PostgreSQL concurrent claim and completion; synthetic row retained")
    finally:engine.dispose()
if __name__=="__main__":main()
