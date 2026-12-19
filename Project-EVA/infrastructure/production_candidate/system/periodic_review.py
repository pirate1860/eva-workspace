"""Finite recurring preview-only series; never applies document changes."""
import json,hashlib
from sqlalchemy import select,insert
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException
from smart_rules import runs,pending_receipt,require_pending
from security import users,Denied
from jobs.job_queue import jobs,uid,encoded
from jobs.worker import PermanentError
from repository import Conflict
class Schedule(BaseModel):
    request_id:str=Field(pattern="^[a-f0-9]{32}$")
    expected_revision:int=Field(ge=0)
    interval_ms:int=Field(ge=60000,le=86400000)
    occurrences:int=Field(ge=2,le=30)
def install(app,db,sec,q,auth):
    @app.post("/system/rules/{key}/periodic-review")
    def create(key:str,x:Schedule,req:Request):
        def op(u):
            with db.connect() as c:row=app.state.rule_get(c,key)
            sec.require(u,row["library_id"],True)
            if row["revision"]!=x.expected_revision:raise Conflict("rule changed")
            series=hashlib.sha256((u+":"+x.request_id).encode()).hexdigest()
            payload={"series":series,"actor":u,"rule_id":key,"library_id":row["library_id"],"revision":row["revision"],"interval_ms":x.interval_ms,"remaining":x.occurrences,"ordinal":1}
            job=q.enqueue("review:"+series+":1","periodic_review",payload,max_attempts=3,delay_ms=x.interval_ms)
            return {"id":job,"series":series,"state":q.status(job)["state"]}
        return auth(req,"periodic_review_create",key,op)
    @app.get("/system/rules/{key}/periodic-review")
    def listing(key:str,req:Request):
        def op(u):
            with db.connect() as c:
                row=app.state.rule_get(c,key);sec.require(u,row["library_id"],True)
                recent=list(c.execute(select(jobs).where(jobs.c.kind=="periodic_review").order_by(jobs.c.available_at.desc(),jobs.c.id).limit(2001)).mappings())
            out=[]
            for r in recent[:2000]:
                p=json.loads(r["payload"])
                if p["rule_id"]==key and p["actor"]==u:
                    out.append({**{k:r[k] for k in ("id","state","available_at","error_code")},"series":p["series"],"ordinal":p["ordinal"],"remaining":p["remaining"],"result":json.loads(r["result"]) if r["result"] else None})
            return {"results":out[:100],"truncated":len(recent)>2000 or len(out)>100}
        return auth(req,"periodic_review_list",key,op)
    @app.get("/system/rules/{key}/periodic-review/{job}/preview")
    def preview(key:str,job:str,req:Request):
        def op(u):
            with db.connect() as c:
                row=app.state.rule_get(c,key);sec.require(u,row["library_id"],True)
                r=c.execute(select(jobs).where(jobs.c.id==job)).mappings().one_or_none()
                if not r or r["kind"]!="periodic_review":raise Denied()
                p=json.loads(r["payload"])
                if p["rule_id"]!=key or p["actor"]!=u:raise Denied()
                if r["state"]!="SUCCEEDED":raise Conflict("preview unavailable")
                result=json.loads(r["result"])
                receipt=c.execute(select(runs).where(runs.c.id==result["run_id"])).mappings().one_or_none()
                if not receipt or (receipt["actor"],receipt["rule_id"],receipt["preview_digest"])!=(u,key,result["preview_digest"]):raise Conflict("invalid receipt")
                require_pending(app,receipt)
            plan=app.state.rule_plan(u,row)
            if plan["preview_digest"]!=result["preview_digest"]:raise Conflict("preview changed")
            return {**plan,"run_id":result["run_id"],"expires_at":json.loads(receipt["result"])["expires_at"]}
        return auth(req,"periodic_review_preview",key,op)
    @app.post("/system/rules/{key}/periodic-review/{job}/cancel")
    def cancel(key:str,job:str,req:Request):
        def op(u):
            with db.connect() as c:
                row=app.state.rule_get(c,key);sec.require(u,row["library_id"],True)
                r=c.execute(select(jobs).where(jobs.c.id==job)).mappings().one_or_none()
                if not r or r["kind"]!="periodic_review":raise Denied()
                p=json.loads(r["payload"])
                if p["rule_id"]!=key or p["actor"]!=u:raise Denied()
            q.cancel(job)
            return {"id":job,"state":q.status(job)["state"]}
        return auth(req,"periodic_review_cancel",key,op)
def handler(app):
    db,sec,q=app.state.db,app.state.sec,app.state.queue
    def execute(p):
        u,key=p["actor"],p["rule_id"]
        try:
            with db.connect() as c:
                if not c.execute(select(users.c.active).where(users.c.id==u)).scalar_one_or_none():raise PermanentError()
                row=app.state.rule_get(c,key)
            sec.require(u,row["library_id"],True)
            if row["library_id"]!=p["library_id"] or row["revision"]!=p["revision"]:raise PermanentError()
            plan=app.state.rule_plan(u,row)
        except (Denied,KeyError,HTTPException,ValueError):raise PermanentError()
        rid=hashlib.sha256((p["series"]+":"+str(p["ordinal"])).encode()).hexdigest()[:32]
        result={"run_id":rid,"preview_digest":plan["preview_digest"],"matched":plan["matched"],"changed":len(plan["changes"]),"approval_required":True}
        def effect(c,job):
            current=app.state.rule_get(c,key)
            if current["revision"]!=p["revision"]:raise Conflict("rule changed")
            c.execute(insert(runs).values(id=rid,rule_id=key,actor=u,preview_digest=plan["preview_digest"],result=pending_receipt(app)))
            if p["remaining"]>1:
                nextp={**p,"remaining":p["remaining"]-1,"ordinal":p["ordinal"]+1}
                now=q.now(c);delay=p["interval_ms"]
                r=dict(id=uid(),dedup_key="review:"+p["series"]+":"+str(nextp["ordinal"]),kind="periodic_review",payload=encoded(nextp),state="PENDING",priority=0,initial_delay=delay,available_at=now+delay,attempt=0,max_attempts=3)
                c.execute(insert(jobs).values(**r));q.event(c,r,"PENDING","enqueued",now)
        return result,effect
    return execute
