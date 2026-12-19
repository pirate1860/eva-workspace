"""Opt-in single-process SQLite automation. No external effects or auto-rule execution."""
import contextvars,json,hashlib,threading,logging
from contextlib import contextmanager
from sqlalchemy import event,select,insert,delete
from jobs.job_queue import jobs
from jobs.worker import PermanentError
from ocr.ocr_engine import identity,source,handler as ocr_handler
from search.index_engine import fingerprint
from processing import cache,extract_for_app,MAX_BYTES,parser_version
from security import Denied,users
actor=contextvars.ContextVar("eva_actor",default=None)
@contextmanager
def actor_scope(user):
    token=actor.set(user)
    try:yield
    finally:actor.reset(token)
EVENT_CAPTURE = """          INSERT INTO persistent_jobs(id,dedup_key,kind,payload,state,priority,initial_delay,available_at,attempt,max_attempts)
          SELECT lower(hex(randomblob(16))), 'event:'||j.id, 'event_review',
            json_object('subscription_id',j.id,'document_id',d.id,'actor',eva_actor(),'revision',NEW.number,'name',d.name,
              'rule_id',json_extract(j.payload,'$.rule_id'),'rule_revision',json_extract(j.payload,'$.rule_revision'),
              'library_id',d.library_id,'extraction_job_id',(SELECT x.id FROM persistent_jobs x WHERE x.kind='extract_body' AND json_extract(x.payload,'$.document_id')=d.id AND json_extract(x.payload,'$.revision')=NEW.number ORDER BY x.rowid DESC LIMIT 1)),
            'PENDING',-10,0,CAST((julianday('now')-2440587.5)*86400000 AS INTEGER),0,1
          FROM persistent_jobs j JOIN documents d ON d.id=NEW.document_id
          WHERE j.kind='event_subscription' AND j.state='SUCCEEDED' AND d.trashed=0
            AND json_extract(j.payload,'$.actor')=eva_actor()
            AND json_extract(j.payload,'$.library_id')=d.library_id
            AND json_extract(j.payload,'$.expires_at')>CAST((julianday('now')-2440587.5)*86400000 AS INTEGER)
            AND NOT EXISTS(SELECT 1 FROM persistent_jobs child WHERE child.dedup_key='event:'||j.id);
          INSERT INTO persistent_job_events(id,job_id,at,state,attempt,code)
          SELECT lower(hex(randomblob(16))),id,available_at,'PENDING',0,'rule_document_event'
          FROM persistent_jobs j WHERE j.kind='event_review' AND j.state='PENDING'
            AND json_extract(j.payload,'$.document_id')=NEW.document_id
            AND json_extract(j.payload,'$.revision')=NEW.number
            AND NOT EXISTS(SELECT 1 FROM persistent_job_events e WHERE e.job_id=j.id);
"""
def install_triggers(db):
    if db.dialect.name!="sqlite":raise ValueError("SQLite only")
    # Register on existing/new pooled connections. SQL function never accepts HTTP data directly.
    @event.listens_for(db,"checkout")
    def register(conn,record,proxy):
        conn.create_function("eva_actor",0,actor.get)
    # TEMP triggers are connection local, persistent jobs are not. Install per checkout.
    @event.listens_for(db,"checkout")
    def triggers(conn,record,proxy):
        for name,operation,condition,table,doc in [
            ("version","INSERT","1","document_versions","NEW.document_id"),
            ("rename","UPDATE OF name","OLD.name<>NEW.name","documents","NEW.id"),
            ("restore","UPDATE OF trashed","OLD.trashed=1 AND NEW.trashed=0","documents","NEW.id")]:
            capture = EVENT_CAPTURE if name=="version" else ""
            conn.execute(f"""CREATE TEMP TRIGGER IF NOT EXISTS eva_auto_{name} AFTER {operation} ON main.{table}
            WHEN eva_actor() IS NOT NULL AND ({condition}) AND EXISTS(SELECT 1 FROM documents WHERE id={doc} AND trashed=0)
            BEGIN
              INSERT INTO persistent_jobs(id,dedup_key,kind,payload,state,priority,initial_delay,available_at,attempt,max_attempts)
              SELECT lower(hex(randomblob(16))), 'auto:'||lower(hex(randomblob(24))), 'extract_body',
                json_object('document_id',d.id,'actor',eva_actor(),'revision',{('NEW.number' if name=='version' else 'd.revision')},'name',d.name),
                'PENDING',0,0,CAST((julianday('now')-2440587.5)*86400000 AS INTEGER),0,3
              FROM documents d WHERE d.id={doc} AND d.trashed=0;
              INSERT INTO persistent_job_events(id,job_id,at,state,attempt,code)
              SELECT lower(hex(randomblob(16))),id,available_at,'PENDING',0,'document_event'
              FROM persistent_jobs WHERE rowid=last_insert_rowid() AND kind='extract_body';
              {capture}
            END""")

def authorize(db,sec,u,key):
    with db.connect() as c:
        if not c.execute(select(users.c.active).where(users.c.id==u)).scalar_one_or_none():raise PermanentError()
    try:sec.document(u,key,True)
    except (Denied,KeyError):raise PermanentError()
def enqueue_child(c,q,parent,kind,payload):
    # Atomic with parent completion; stable child ID/key derived from parent ID and kind.
    from jobs.job_queue import uid
    key="chain:"+parent["id"]+":"+kind
    old=c.execute(select(jobs.c.id).where(jobs.c.dedup_key==key)).scalar_one_or_none()
    if old:return old
    k=uid();now=q.now(c)
    c.execute(insert(jobs).values(id=k,dedup_key=key,kind=kind,payload=json.dumps(payload,sort_keys=True),state="PENDING",priority=0,initial_delay=0,available_at=now,attempt=0,max_attempts=3))
    q.event(c,{"id":k,"attempt":0},"PENDING","chain_enqueued",now)
    return k
def handlers(app):
    db,sec,repo,q=app.state.db,app.state.sec,app.state.repo,app.state.queue
    source=app.state.text_source
    version=parser_version(app.state.parser_mode)
    def extraction(payload):
        key,u=payload["document_id"],payload["actor"]
        authorize(db,sec,u,key)
        with db.connect() as c:r=identity(c,key)
        if not r or (r["revision"],r["name"])!=(payload["revision"],payload["name"]):return {"outcome":"stale"},None
        if r["size_bytes"]>MAX_BYTES:mime,state,txt="application/octet-stream","TOO_LARGE",""
        else:mime,state,txt=extract_for_app(app,repo.storage.get(r["sha256"]),r["name"])
        data=dict(document_id=key,revision=r["revision"],parser_version=version,sha256=r["sha256"],source_name=r["name"],mime=mime,state=state,text=txt)
        def effect(c,job):
            if identity(c,key,True)!=r:raise RuntimeError("source changed")
            c.execute(delete(cache).where(cache.c.document_id==key,cache.c.revision==r["revision"],cache.c.parser_version==version))
            c.execute(insert(cache).values(**data))
            if state not in ("READY","EMPTY"):return
            if mime=="application/pdf" and state=="EMPTY":
                enqueue_child(c,q,job,"auto_ocr",{"source":r,"actor":u,"language":app.state.auto_ocr_language,"parser_mode":app.state.parser_mode})
            else:
                effective=source(c,key)
                enqueue_child(c,q,job,"index_body",{"document_id":key,"actor":u,"fingerprint":fingerprint(effective)})
        return {"outcome":state},effect
    def recognize(payload):
        authorize(db,sec,payload["actor"],payload["source"]["id"])
        result,effect=ocr_handler(db,repo,sec,process_timeout=app.state.parser_timeout if app.state.parser_mode=="process" else None)(payload)
        if effect is None:return result,None
        def combined(c,job):
            effect(c,job)
            key=payload["source"]["id"];effective=source(c,key)
            if effective:enqueue_child(c,q,job,"index_body",{"document_id":key,"actor":payload["actor"],"fingerprint":fingerprint(effective)})
        return result,combined
    return {"extract_body":extraction,"auto_ocr":recognize}
class Worker:
    def __init__(self,step,interval=.25):
        self.step=step;self.interval=interval;self.stop_event=threading.Event();self.thread=None
    def start(self):
        if self.thread is not None:raise RuntimeError("already started")
        self.thread=threading.Thread(target=self.loop,name="eva-worker",daemon=False);self.thread.start()
    def loop(self):
        while not self.stop_event.is_set():
            try:worked=self.step()
            except Exception:logging.exception("EVA worker iteration failed");worked=None
            if worked is None:self.stop_event.wait(self.interval)
    def stop(self):
        self.stop_event.set()
        if self.thread:self.thread.join()
