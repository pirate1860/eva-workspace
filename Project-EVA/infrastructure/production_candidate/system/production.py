"""Opt-in PG/S3 integration candidate. No public deployment or automatic migration."""
import os,sys,json,re,argparse,getpass
from pathlib import Path
from contextlib import contextmanager,asynccontextmanager
from urllib.parse import urlsplit
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from server_system import assemble,expected_tables,METAS,core_metadata,work_once
from repository import Repository,uid
from security import Security,users,grants
from schema import libraries,groups
from cas_s3 import VerifiedS3
from transfer_s3 import S3Transfer
from sqlalchemy import create_engine,inspect,select,insert,text
from sqlalchemy.engine import make_url
from alembic.config import Config
from alembic import command
from alembic.script import ScriptDirectory
import boto3
from botocore.config import Config as S3Config
LOCK=76131234001
def config(env=None):
    e=os.environ if env is None else env
    url=make_url(e["EVA_PG_URL"])
    if url.drivername!="postgresql+psycopg" or not url.database:raise ValueError("PG psycopg3 URL required")
    if not re.fullmatch(r"eva_(test|candidate)_[a-z0-9_]{1,40}",url.database):raise ValueError("isolated candidate database required")
    endpoint=e["EVA_S3_ENDPOINT"];u=urlsplit(endpoint)
    if u.scheme!="https" or not u.hostname or u.username or u.password or u.query or u.fragment or u.path not in ("","/"):raise ValueError("HTTPS S3 endpoint required")
    bucket=e["EVA_S3_BUCKET"];prefix=e["EVA_S3_PREFIX"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]",bucket):raise ValueError("invalid bucket")
    if not re.fullmatch(r"eva-candidate/[a-z0-9_-]{1,64}",prefix):raise ValueError("dedicated prefix required")
    return url,endpoint,bucket,prefix
def migration_config():return Config(str(HERE.parent/"alembic.ini"))
def schema_gate(c):
    if c.dialect.name!="postgresql":raise RuntimeError("PostgreSQL required")
    ins=inspect(c)
    if set(ins.get_table_names(schema="public"))!=expected_tables()|{"alembic_version"}:raise RuntimeError("unexpected table set")
    if ins.get_view_names(schema="public"):raise RuntimeError("unexpected views")
    rev=c.execute(text("SELECT version_num FROM public.alembic_version")).scalars().all()
    if rev!=[ScriptDirectory.from_config(migration_config()).get_current_head()]:raise RuntimeError("migration head mismatch")
    for m in (core_metadata,*METAS):
        for name,t in m.tables.items():
            actual={x["name"]:x for x in ins.get_columns(name,schema="public")}
            if set(actual)!=set(t.columns.keys()):raise RuntimeError("column mismatch: "+name)
            if ins.get_pk_constraint(name,schema="public")["constrained_columns"]!=[x.name for x in t.primary_key.columns]:raise RuntimeError("PK mismatch: "+name)
            if any(actual[x.name]["nullable"]!=x.nullable for x in t.columns):raise RuntimeError("nullability mismatch: "+name)
def engine_for(url):
    return create_engine(url,pool_pre_ping=True,connect_args={"connect_timeout":5,"options":"-c search_path=public -c statement_timeout=30000 -c lock_timeout=5000"})
@contextmanager
def exclusive(db):
    # Session lock; same application database only. Not a substitute for role restrictions.
    with db.connect() as c:
        if not c.execute(text("SELECT pg_try_advisory_lock(:k)"),{"k":LOCK}).scalar_one():raise RuntimeError("another EVA candidate process is active")
        c.commit()
        try:yield
        finally:
            try:
                if not c.execute(text("SELECT pg_advisory_unlock(:k)"),{"k":LOCK}).scalar_one():raise RuntimeError("candidate lock lost")
                c.commit()
            except BaseException:
                c.invalidate();raise
def storage_for(endpoint,bucket,prefix):
    return VerifiedS3(boto3.client("s3",endpoint_url=endpoint,config=S3Config(connect_timeout=5,read_timeout=30,retries={"max_attempts":2})),bucket,prefix)
def initialize(db,store,username,password):
    import secrets
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}",username) or not 12<=len(password)<=256:raise ValueError("invalid credentials")
    salt=secrets.token_bytes(16);pw=Security.password_hash(password,salt)
    repo=Repository(db,store);u,lib,g=[uid() for _ in range(3)]
    data=b"Project EVA isolated candidate"
    with db.begin() as c:
        if c.execute(select(users.c.id)).first():raise RuntimeError("already initialized")
        c.execute(insert(users).values(id=u,username=username,salt=salt,password_hash=pw,active=True))
        c.execute(insert(libraries).values(id=lib,name="EVA Candidate"))
        c.execute(insert(grants).values(user_id=u,library_id=lib,role="owner"))
        c.execute(insert(groups).values(id=g,library_id=lib,name="Inbox"))
        k=repo.storage.put(data)
        d=repo._create(c,lib,g,"Welcome.txt",k,len(data))
    return u,lib,g,d
def application(db,store,staging):
    with db.connect() as c:schema_gate(c)
    repo=Repository(db,store)
    return assemble(Path(staging).parent,(db,repo,S3Transfer(repo,staging,create_schema=False),Security(db,create_schema=False)))
def main():
    ap=argparse.ArgumentParser();ap.add_argument("command",choices=["migrate-empty","init","serve","work-once","check"])
    ap.add_argument("--staging",required=True);ap.add_argument("--port",type=int,default=8765);ap.add_argument("--username",default="owner")
    a=ap.parse_args()
    if os.environ.get("EVA_CONFIRM_DISPOSABLE")!="YES":ap.error("isolated candidate confirmation required")
    url,endpoint,bucket,prefix=config();db=engine_for(url)
    try:
        with exclusive(db):
            if a.command=="migrate-empty":
                with db.connect() as c:
                    ins=inspect(c)
                    if ins.get_table_names(schema="public") or ins.get_view_names(schema="public"):raise RuntimeError("migration requires empty public schema")
                with db.begin() as c:
                    cfg=migration_config();cfg.attributes["connection"]=c
                    command.upgrade(cfg,"head")
                with db.connect() as c:schema_gate(c)
                print("Migration verified");return
            with db.connect() as c:schema_gate(c)
            if a.command=="check":print("Schema gate passed");return
            store=storage_for(endpoint,bucket,prefix)
            if a.command=="init":
                pw=getpass.getpass("Password: ")
                if pw!=getpass.getpass("Confirm: "):raise RuntimeError("password mismatch")
                initialize(db,store,a.username,pw);print("Initialized candidate");return
            app=application(db,store,a.staging)
            if a.command=="work-once":print(work_once(app));return
            import uvicorn
            # Existing application lifespan disposes the pool; keep session lock connection checked out.
            uvicorn.run(app,host="127.0.0.1",port=a.port,workers=1,proxy_headers=False)
    finally:db.dispose()
if __name__=="__main__":main()
