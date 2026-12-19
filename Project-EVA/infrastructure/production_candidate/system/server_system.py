"""Unified local system candidate. Explicitly initialized isolated data only."""
import sys,json,os,argparse,getpass
from pathlib import Path
from contextlib import contextmanager
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from bootstrap import metadata as core_metadata
from server import initialize,build
from sqlalchemy import create_engine
from repository import configure
from engine import Transfer
from security import Security
from repository import Repository,Conflict
from storage import LocalStorage
from security import Unauthorized,Denied
from sqlalchemy import inspect,select
from sqlalchemy.exc import IntegrityError,NoResultFound
from jobs.job_queue import Queue,jobs,metadata as jm,Conflict as JobConflict
from jobs.worker import run_once
from search.index_engine import metadata as sm,enqueue_index,handler as index_handler,search,fingerprint,projection,postings,grams
from search_engine import parse
from ocr.ocr_engine import metadata as om,enqueue_ocr,handler as ocr_handler,source as ocr_source,identity
from documents.advanced import Advanced,metadata as am,fields
from external.external_engine import Registry,metadata as em
from fastapi import Request,HTTPException
from pydantic import BaseModel,Field
from typing import Literal,Any
MARKER="EVA_SYSTEM.json"
METAS=(jm,sm,om,em,am)
def expected_tables():return set(core_metadata.tables).union(*(set(m.tables) for m in METAS))
def init(path,username,password):
    path=Path(path)
    if path.exists():raise FileExistsError("system directory must not exist")
    path.mkdir(parents=True)
    result=initialize(path,username,password)
    app=build(path)
    try:
        for m in METAS:m.create_all(app.state.db)
        if set(inspect(app.state.db).get_table_names())!=expected_tables():raise RuntimeError("unexpected schema")
        (path/MARKER).write_text(json.dumps({"format":1,"schema":"system-030"}))
    finally:app.state.db.dispose()
    return result
class Query(BaseModel):
    library_id:str
    query:str=Field(min_length=1,max_length=2048)
    limit:int=Field(default=50,ge=1,le=100)
    offset:int=Field(default=0,ge=0,le=1000)
class FieldDef(BaseModel):
    name:str=Field(min_length=1,max_length=128)
    kind:Literal["text","number","boolean","date"]
class Batch(BaseModel):
    document_ids:list[str]=Field(min_length=1,max_length=100)
    value:Any=None
class Apply(Batch):
    digest:str=Field(pattern="^[a-f0-9]{64}$")
class Label(BaseModel):
    name:str=Field(min_length=1,max_length=128)
    note:str=Field(default="",max_length=4096)
class Restore(BaseModel):
    expected_revision:int=Field(ge=0)
def check_schema(path):
    path=Path(path)
    if json.loads((path/MARKER).read_text())!={"format":1,"schema":"system-030"}:raise RuntimeError("invalid system marker")
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((path/"eva.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as c:
        if c.execute("PRAGMA user_version").fetchone()[0]!=6:raise RuntimeError("Core schema mismatch")
        if {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}!=expected_tables():raise RuntimeError("system table mismatch")
        for m in (core_metadata,*METAS):
            for name,t in m.tables.items():
                rows=c.execute('PRAGMA table_info("'+name+'")').fetchall()
                if {r[1] for r in rows}!=set(t.columns.keys()):raise RuntimeError("column mismatch: "+name)
                if [r[1] for r in sorted(rows,key=lambda r:r[5]) if r[5]]!=[x.name for x in t.primary_key.columns]:raise RuntimeError("primary key mismatch: "+name)
def make_app(path,allowed_roots=(),automation=False, start_worker=True, auto_ocr_language="eng",parser_mode="inline",parser_timeout=12):
    path=Path(path)
    check_schema(path)
    db=create_engine("sqlite:///"+str(path.resolve()/"eva.sqlite"))
    configure(db)
    from automation import actor_scope,install_triggers,Worker,handlers
    if automation:install_triggers(db)
    repo=Repository(db,LocalStorage(path/"objects"))
    return assemble(path,(db,repo,Transfer(repo,path/"staging",max_size=32*1024*1024),Security(db)),allowed_roots,automation,start_worker,auto_ocr_language,parser_mode,parser_timeout)
source=ocr_source

def assemble(path,components,allowed_roots=(),automation=False,start_worker=True,auto_ocr_language="eng",parser_mode="inline",parser_timeout=12):
    if parser_mode not in ("inline","process") or not 0<parser_timeout<=60:raise ValueError("invalid parser configuration")
    if parser_mode=="process" and sys.platform!="linux":raise ValueError("process parser requires Linux")
    if auto_ocr_language not in ("eng","chi_sim","eng+chi_sim"):raise ValueError("unsupported auto OCR language")
    db,repo,transfer,sec=components
    from automation import actor_scope,Worker
    def source(c,key,lock=False):return ocr_source(c,key,lock,mode=parser_mode)
    app=build(path,components,text_source=source,actor_scope=actor_scope if automation else None);app.version="0.6.5"
    q=Queue(db);adv=Advanced(db,repo,sec);external=Registry(db,sec,allowed_roots)
    app.state.text_source=source;app.state.queue=q;app.state.repo=repo;app.state.auto_ocr_language=auto_ocr_language;app.state.parser_mode=parser_mode;app.state.parser_timeout=parser_timeout
    # Startup is a single-instance boundary. Revoke old or incompatible pending receipts
    # permanently, so switching back cannot revive an approval.
    from smart_rules import runs
    from sqlalchemy import update,insert
    from security import audit
    from uuid import uuid4
    with db.begin() as c:
        for old in c.execute(select(runs.c.id,runs.c.result).where(runs.c.result.is_not(None))).mappings():
            value=json.loads(old["result"])
            if value.get("approval_state")=="PENDING" and value.get("parser_mode")!=parser_mode:
                changed=c.execute(update(runs).where(runs.c.id==old["id"],runs.c.result==old["result"]).values(result=json.dumps({"approval_state":"REVOKED"})))
                if changed.rowcount==1:
                    c.execute(insert(audit).values(id=str(uuid4()),actor=None,action="approval_mode_revoked",target=old["id"],outcome="ok",occurred_at=int(sec.clock())))
    def auth(req,action,target,fn):
        with sec.lock:
            try:
                header=req.headers.get("authorization","");u=sec.authenticate(header[7:] if header.startswith("Bearer ") else "")
            except Unauthorized:raise HTTPException(401,"authentication required")
            try:
                with actor_scope(u):r=fn(u)
            except (Denied,KeyError,NoResultFound):sec.record(u,action,target,"denied");raise HTTPException(404,"resource not found")
            except (Conflict,JobConflict,IntegrityError):sec.record(u,action,target,"conflict");raise HTTPException(409,"conflict")
            except ValueError:sec.record(u,action,target,"error");raise HTTPException(400,"invalid request")
            sec.record(u,action,target,"ok");return r
    from bulk_exchange import install as install_exchange
    install_exchange(app,db,repo,sec,auth)
    from staged_exchange import install as install_staged
    install_staged(app,db,repo,transfer,sec,q,auth)
    from metadata_query import install as install_metadata
    install_metadata(app,db,repo,sec,auth,source)
    from structured_groups import install as install_structured
    install_structured(app,db,sec,auth,source)
    from reader_preview import install as install_preview
    install_preview(app,db,repo,sec,auth)
    from rule_schedule import install as install_schedule
    install_schedule(app,db,sec,q,auth)
    from periodic_review import install as install_review
    install_review(app,db,sec,q,auth)
    from event_review import install as install_events
    install_events(app,db,sec,q,auth,automation and db.dialect.name=="sqlite")
    from event_review import scope_guard
    app.state.approval_scope_guard=lambda row:scope_guard(db,row)
    from knowledge_links import install as install_links
    install_links(app,db,sec,auth,source)
    from cross_library import install as install_cross
    install_cross(app,db,repo,sec,auth,source)
    from tag_tree import install as install_tag_tree
    install_tag_tree(app,db,sec,auth)
    def status(u,k):
        try:r=q.status(k)
        except NoResultFound:raise KeyError(k)
        payload=json.loads(r["payload"])
        doc=payload.get("document_id") or payload.get("source",{}).get("id")
        if not doc:raise Denied()
        sec.document(u,doc)
        # No lease token, actor, payload, worker identity or private result contents exposed.
        return {x:r[x] for x in ("id","kind","state","attempt","max_attempts","error_code")}
    @app.get("/system/documents/{key}/intelligence")
    def experimental_intelligence(key:str,req:Request):
        from intelligence import recommend
        from intelligence_eval.ranking import rank
        return auth(req,"experimental_intelligence",key,lambda u:recommend(db,sec,u,key,10,source,rank))
    @app.get("/system/documents/{key}/jobs")
    def document_jobs(key:str,req:Request):
        def op(u):
            sec.document(u,key)
            # Bounded recent queue scan; explicit coverage flag, not a complete history.
            with db.connect() as c:
                recent=list(c.execute(select(jobs).order_by(jobs.c.available_at.desc(),jobs.c.id).limit(2001)).mappings())
            result=[]
            for row in recent[:2000]:
                payload=json.loads(row["payload"])
                if (payload.get("document_id") or payload.get("source",{}).get("id"))==key:
                    result.append({x:row[x] for x in ("id","kind","state","attempt","max_attempts","error_code")})
            return {"results":result[:100],"truncated":len(recent)>2000 or len(result)>100}
        return auth(req,"document_jobs",key,op)
    @app.get("/workspace",include_in_schema=False)
    def system_workspace():
        from fastapi.responses import HTMLResponse
        return HTMLResponse((HERE/"workspace_system.html").read_text(encoding="utf-8"))
    @app.post("/system/documents/{key}/index")
    def index(key:str,req:Request):
        def op(u):
            sec.document(u,key,True)
            with db.connect() as c:current=source(c,key)
            if not current:raise ValueError("no current extraction")
            fp=fingerprint(current)
            from search.index_engine import VERSION,integrity
            import hashlib
            data={"document_id":key,"fingerprint":fp,"actor":u}
            dedup="index:"+key+":"+hashlib.sha256((VERSION+":"+fp+":"+u).encode()).hexdigest()
            with db.connect() as c:valid=integrity(c,key,source)["state"]=="VALID"
            k=q.enqueue(dedup,"index_body",data)
            # Resolve latest successor even after repair restores a valid projection.
            for _ in range(100):
                successor="index-repair:"+k+":"+hashlib.sha256(dedup.encode()).hexdigest()
                with db.connect() as c:
                    next_id=c.execute(select(jobs.c.id).where(jobs.c.dedup_key==successor)).scalar_one_or_none()
                if next_id:
                    k=next_id
                    continue
                old=q.status(k)
                if valid or old["state"] not in ("FAILED","CANCELLED","SUCCEEDED"):break
                k=q.rebuild(k,successor,"index_body",data)
                break
            else:raise ValueError("index repair history limit")
            if not k:raise ValueError("no current extraction")
            return status(u,k)
        return auth(req,"index_enqueue",key,op)
    @app.post("/system/documents/{key}/ocr")
    def ocr(key:str,req:Request):
        return auth(req,"ocr_enqueue",key,lambda u:status(u,enqueue_ocr(q,sec,u,key,mode=parser_mode,repair=True)))
    @app.get("/system/jobs/{key}")
    def job(key:str,req:Request):return auth(req,"job_status",key,lambda u:status(u,key))
    @app.post("/system/jobs/{key}/rebuild")
    def rebuild_job(key:str,req:Request):
        def op(u):
            old=q.status(key);payload=json.loads(old["payload"])
            doc=payload.get("document_id") or payload.get("source",{}).get("id")
            if not doc:raise Denied()
            sec.document(u,doc,True)
            with db.connect() as c:
                if old["kind"]=="index_body":
                    current=source(c,doc)
                    if not current:raise ValueError("no current extraction")
                    data={"document_id":doc,"fingerprint":fingerprint(current),"actor":u}
                elif old["kind"] in ("ocr_pdf","auto_ocr"):
                    current=identity(c,doc)
                    if not current:raise ValueError("no current document")
                    data={"source":current,"language":payload["language"],"actor":u,"parser_mode":parser_mode}
                elif old["kind"]=="extract_body":
                    current=identity(c,doc)
                    if not current:raise ValueError("no current document")
                    data={"document_id":doc,"revision":current["revision"],"name":current["name"],"actor":u}
                else:raise Denied()
            import hashlib
            digest=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
            new=q.rebuild(key,"rebuild:"+key+":"+digest,old["kind"],data)
            return status(u,new)
        return auth(req,"job_rebuild",key,op)
    @app.get("/system/documents/{key}/index-integrity")
    def index_integrity(key:str,req:Request):
        def op(u):
            sec.document(u,key)
            from search.index_engine import integrity
            with db.connect() as c:return integrity(c,key,source)
        return auth(req,"index_integrity",key,op)
    @app.post("/system/search")
    def query(x:Query,req:Request):return auth(req,"indexed_search",x.library_id,lambda u:search(db,sec,u,x.library_id,parse(x.query),x.limit,x.offset,source))
    @app.get("/system/libraries/{lib}/fields")
    def list_fields(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c:return [dict(r) for r in c.execute(select(fields).where(fields.c.library_id==lib)).mappings()]
        return auth(req,"fields_list",lib,op)
    @app.post("/system/libraries/{lib}/fields")
    def define(lib:str,x:FieldDef,req:Request):return auth(req,"field_define",lib,lambda u:{"id":adv.define(u,lib,x.name,x.kind)})
    @app.post("/system/fields/{key}/preview")
    def preview(key:str,x:Batch,req:Request):return auth(req,"batch_preview",key,lambda u:adv.preview(u,key,x.document_ids,x.value))
    @app.post("/system/fields/{key}/apply")
    def apply(key:str,x:Apply,req:Request):return auth(req,"batch_apply",key,lambda u:{"changed":adv.apply(u,key,x.document_ids,x.value,x.digest)})
    @app.get("/system/documents/{key}/fields")
    def get_fields(key:str,req:Request):return auth(req,"fields_read",key,lambda u:adv.read(u,key))
    @app.get("/system/documents/{key}/versions")
    def history(key:str,req:Request):return auth(req,"version_history",key,lambda u:adv.history(u,key))
    @app.put("/system/documents/{key}/versions/{rev}/label")
    def label(key:str,rev:int,x:Label,req:Request):
        def op(u):adv.name_version(u,key,rev,x.name,x.note);return {"ok":True}
        return auth(req,"version_label",key,op)
    @app.post("/system/documents/{key}/versions/{rev}/restore")
    def restore(key:str,rev:int,x:Restore,req:Request):return auth(req,"version_restore",key,lambda u:{"revision":adv.restore_version(u,key,rev,x.expected_revision)})
    # External path registration is operator-only; no path supplied by HTTP clients.
    @app.get("/system/external/{key}")
    def external_inventory(key:str,req:Request):return auth(req,"external_inventory",key,lambda u:external.inventory(u,key))
    @app.get("/system/external/{key}/search")
    def external_search(key:str,query:str,req:Request):return auth(req,"external_search",key,lambda u:external.search(u,key,query))
    if automation and start_worker:
        from contextlib import asynccontextmanager
        import asyncio
        original=app.router.lifespan_context
        @asynccontextmanager
        async def lifespan(application):
            async with original(application):
                worker=Worker(lambda:work_once(application));worker.start()
                try:yield
                finally:await asyncio.to_thread(worker.stop)
        app.router.lifespan_context=lifespan
    app.openapi_schema=None
    return app
def work_once(app):
    # Trusted operator, not exposed over HTTP; hold single-instance security boundary.
    db=app.state.db;sec=app.state.sec;q=app.state.queue
    def guarded_index(payload):
        actor=payload.get("actor")
        if not actor:
            # Legacy tasks have no attributable actor: explicit rebuild required.
            from jobs.worker import PermanentError
            raise PermanentError()
        from security import users
        with db.connect() as c:
            active=c.execute(select(users.c.active).where(users.c.id==actor)).scalar_one_or_none()
        if not active:
            from jobs.worker import PermanentError
            raise PermanentError()
        try:sec.document(actor,payload["document_id"],True)
        except Denied:
            from jobs.worker import PermanentError
            raise PermanentError()
        return index_handler(db,app.state.text_source)(payload)
    with sec.lock:return run_once(q,"local-operator",{"event_review":__import__("event_review").handler(app),"periodic_review":__import__("periodic_review").handler(app),"approved_rule":__import__("rule_schedule").handler(app),"index_body":guarded_index,"ocr_pdf":ocr_handler(db,app.state.repo,sec,process_timeout=app.state.parser_timeout if app.state.parser_mode=="process" else None),**__import__("automation").handlers(app)},lease_ms=300000)
if __name__=="__main__":
    import uvicorn
    ap=argparse.ArgumentParser();ap.add_argument("command",choices=["init","serve","work-once"]);ap.add_argument("--data",required=True);ap.add_argument("--username",default="owner");ap.add_argument("--port",type=int,default=8765);ap.add_argument("--offline",action="store_true");ap.add_argument("--automation",action="store_true");ap.add_argument("--auto-ocr-language",choices=["eng","chi_sim","eng+chi_sim"],default="eng")
    ap.add_argument("--parser-mode",choices=["inline","process"],default="inline");a=ap.parse_args()
    if a.command=="init":
        pw=getpass.getpass("Password: ")
        if pw!=getpass.getpass("Confirm: "):raise SystemExit("password mismatch")
        init(a.data,a.username,pw)
    else:
        if a.command=="work-once" and not a.offline:ap.error("stop all EVA instances and confirm --offline")
        app=make_app(a.data,automation=a.automation,auto_ocr_language=a.auto_ocr_language,parser_mode=a.parser_mode)
        if a.command=="serve":uvicorn.run(app,host="127.0.0.1",port=a.port,workers=1,proxy_headers=False)
        else:
            try:print(work_once(app))
            finally:app.state.db.dispose()
