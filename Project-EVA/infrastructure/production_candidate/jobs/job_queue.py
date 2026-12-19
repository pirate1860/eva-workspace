"""Persistent queue reference. SQLite serialized writes; PostgreSQL row locks.
At-least-once execution; fencing protects queue transitions, not external side effects.
"""
import json, time, uuid, hashlib
from sqlalchemy import (MetaData,Table,Column,String,Text,Integer,BigInteger,CheckConstraint,Index,ForeignKey,
    select,insert,update,and_,or_)
from contextlib import contextmanager
metadata=MetaData()
jobs=Table("persistent_jobs",metadata,
    Column("id",String(36),primary_key=True),
    Column("dedup_key",String(128),nullable=False,unique=True),
    Column("kind",String(64),nullable=False),
    Column("payload",Text,nullable=False),
    Column("state",String(16),nullable=False),
    Column("priority",Integer,nullable=False),
    Column("initial_delay",BigInteger,nullable=False),
    Column("available_at",BigInteger,nullable=False),
    Column("attempt",Integer,nullable=False),
    Column("max_attempts",Integer,nullable=False),
    Column("lease_until",BigInteger),
    Column("lease_token",String(36)),
    Column("worker",String(128)),
    Column("result",Text),
    Column("error_code",String(64)),
    CheckConstraint("state IN ('PENDING','RUNNING','RETRY_WAIT','SUCCEEDED','FAILED','CANCELLED')"),
    CheckConstraint("attempt >= 0 AND attempt <= max_attempts AND max_attempts BETWEEN 1 AND 10"),
    CheckConstraint("(state = 'RUNNING' AND lease_token IS NOT NULL AND lease_until IS NOT NULL AND worker IS NOT NULL) OR (state <> 'RUNNING' AND lease_token IS NULL AND lease_until IS NULL AND worker IS NULL)"))
Index("ix_jobs_ready",jobs.c.state,jobs.c.available_at,jobs.c.priority)
Index("ix_jobs_lease",jobs.c.state,jobs.c.lease_until)
events=Table("persistent_job_events",metadata,
    Column("id",String(36),primary_key=True),Column("job_id",String(36),ForeignKey("persistent_jobs.id"),nullable=False),
    Column("at",BigInteger,nullable=False),Column("state",String(16),nullable=False),
    Column("attempt",Integer,nullable=False),Column("code",String(64),nullable=False))
Index("ix_job_events_job",events.c.job_id,events.c.at)
class Conflict(ValueError):pass
class LostLease(Conflict):pass
def encoded(x):
    s=json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    if len(s.encode("utf-8"))>65536:raise ValueError("JSON limit")
    return s
def uid():return str(uuid.uuid4())
class Queue:
    def __init__(self,engine,clock=None):
        if engine.dialect.name not in ("sqlite","postgresql"):raise ValueError("unsupported dialect")
        self.engine=engine;self.clock=clock
    def now(self,c):
        if self.clock:return int(self.clock())
        if c.dialect.name=="postgresql":
            from sqlalchemy import text
            return int(c.execute(text("SELECT floor(extract(epoch from clock_timestamp())*1000)")).scalar_one())
        return time.time_ns()//1000000
    @contextmanager
    def tx(self):
        with self.engine.connect() as c:
            if c.dialect.name=="sqlite":c.exec_driver_sql("BEGIN IMMEDIATE")
            else:c.begin()
            try:yield c;c.commit()
            except BaseException:c.rollback();raise
    def event(self,c,row,state,code,now):
        c.execute(insert(events).values(id=uid(),job_id=row["id"],at=now,state=state,attempt=row["attempt"],code=code))
    def enqueue(self,key,kind,payload,priority=0,max_attempts=3,delay_ms=0):
        if not 1<=len(key)<=128 or not 1<=len(kind)<=64 or not -100<=priority<=100 or not 1<=max_attempts<=10 or not 0<=delay_ms<=86400000:raise ValueError("invalid job")
        data=encoded(payload)
        with self.tx() as c:
            now=self.now(c);row=dict(id=uid(),dedup_key=key,kind=kind,payload=data,state="PENDING",priority=priority,initial_delay=delay_ms,available_at=now+delay_ms,attempt=0,max_attempts=max_attempts)
            if c.dialect.name=="sqlite":from sqlalchemy.dialects.sqlite import insert as upsert
            else:from sqlalchemy.dialects.postgresql import insert as upsert
            r=c.execute(upsert(jobs).values(**row).on_conflict_do_nothing(index_elements=["dedup_key"]))
            if r.rowcount:self.event(c,row,"PENDING","enqueued",now);return row["id"]
            old=c.execute(select(jobs).where(jobs.c.dedup_key==key)).mappings().one()
            if (old["kind"],old["payload"],old["priority"],old["max_attempts"],old["initial_delay"])!=(kind,data,priority,max_attempts,delay_ms):raise Conflict("dedup key reused with different definition")
            return old["id"]
    def rebuild(self,old_id,key,kind,payload):
        """Explicit replacement only; prior receipt remains immutable.
        Caller must reauthorize and rederive current payload, never blindly replay.
        """
        with self.tx() as c:
            old=self._locked(c,old_id)
            if old["state"] not in ("FAILED","CANCELLED","SUCCEEDED"):raise Conflict("job is not terminal")
        return self.enqueue(key,kind,payload)
    def _locked(self,c,key):
        q=select(jobs).where(jobs.c.id==key)
        if c.dialect.name=="postgresql":q=q.with_for_update()
        row=c.execute(q).mappings().one_or_none()
        if row is None:raise KeyError(key)
        return dict(row)
    def _transition(self,c,row,state,code,now,**values):
        c.execute(update(jobs).where(jobs.c.id==row["id"]).values(state=state,lease_until=None,lease_token=None,worker=None,**values))
        self.event(c,row,state,code,now)
    def recover(self,limit=100):
        with self.tx() as c:
            now=self.now(c)
            q=select(jobs).where(jobs.c.state=="RUNNING",jobs.c.lease_until<=now).order_by(jobs.c.lease_until,jobs.c.id).limit(limit)
            if c.dialect.name=="postgresql":q=q.with_for_update(skip_locked=True)
            rows=list(c.execute(q).mappings())
            for row in rows:self._retry(c,row,now,"lease_expired")
            return len(rows)
    def _retry(self,c,row,now,code):
        state="FAILED" if row["attempt"]>=row["max_attempts"] else "RETRY_WAIT"
        delay=min(60000,1000*2**(row["attempt"]-1))
        self._transition(c,row,state,code,now,available_at=now+delay,error_code=code)
    def claim(self,worker,kinds,lease_ms=30000):
        if not 1<=len(worker)<=128 or not 1<=lease_ms<=3600000 or not kinds:raise ValueError("invalid claim")
        with self.tx() as c:
            now=self.now(c)
            q=select(jobs).where(jobs.c.state.in_(["PENDING","RETRY_WAIT"]),jobs.c.available_at<=now,jobs.c.kind.in_(tuple(kinds))).order_by(jobs.c.priority.desc(),jobs.c.available_at,jobs.c.id).limit(1)
            if c.dialect.name=="sqlite" and "event_review" in kinds:
                from sqlalchemy import text
                q=q.where(text("""(persistent_jobs.kind <> 'event_review' OR NOT EXISTS (
                    SELECT 1 FROM persistent_jobs upstream
                    WHERE (upstream.id=json_extract(persistent_jobs.payload,'$.extraction_job_id')
                       OR upstream.dedup_key='chain:'||json_extract(persistent_jobs.payload,'$.extraction_job_id')||char(58)||'auto_ocr')
                    AND upstream.state IN ('PENDING','RUNNING','RETRY_WAIT')
                ))"""))
            if c.dialect.name=="postgresql":q=q.with_for_update(skip_locked=True)
            row=c.execute(q).mappings().one_or_none()
            if row is None:return None
            row=dict(row);row.update(state="RUNNING",attempt=row["attempt"]+1,worker=worker,lease_until=now+lease_ms,lease_token=uid())
            c.execute(update(jobs).where(jobs.c.id==row["id"]).values(**{k:row[k] for k in ("state","attempt","worker","lease_until","lease_token")}))
            self.event(c,row,"RUNNING","claimed",now);return row
    def _leased(self,c,key,token):
        row=self._locked(c,key);now=self.now(c)
        if row["state"]!="RUNNING" or row["lease_token"]!=token or row["lease_until"]<=now:raise LostLease("lease not current")
        return row,now
    def heartbeat(self,key,token,lease_ms=30000):
        if not 1<=lease_ms<=3600000:raise ValueError("invalid lease")
        with self.tx() as c:
            row,now=self._leased(c,key,token)
            until=max(row["lease_until"],now+lease_ms)
            c.execute(update(jobs).where(jobs.c.id==key).values(lease_until=until));return until
    def succeed(self,key,token,result,effect=None):
        data=encoded(result)
        with self.tx() as c:
            row,now=self._leased(c,key,token)
            if effect is not None:effect(c,row)
            self._transition(c,row,"SUCCEEDED","completed",now,result=data,error_code=None)
    def fail(self,key,token,code="handler_failed",retryable=True):
        if not 1<=len(code)<=64:raise ValueError("invalid code")
        with self.tx() as c:
            row,now=self._leased(c,key,token)
            if retryable:self._retry(c,row,now,code)
            else:self._transition(c,row,"FAILED",code,now,error_code=code)
    def cancel(self,key):
        with self.tx() as c:
            row=self._locked(c,key)
            if row["state"]=="CANCELLED":return
            if row["state"] not in ("PENDING","RETRY_WAIT"):raise Conflict("cannot cancel current state")
            self._transition(c,row,"CANCELLED","cancelled",self.now(c))
    def status(self,key):
        with self.engine.connect() as c:return dict(c.execute(select(jobs).where(jobs.c.id==key)).mappings().one())
    def history(self,key):
        with self.engine.connect() as c:return [dict(r) for r in c.execute(select(events).where(events.c.job_id==key).order_by(events.c.at,events.c.attempt,events.c.id)).mappings()]
