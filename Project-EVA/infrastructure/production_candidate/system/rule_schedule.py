"""Approved one-shot rule execution; no recurring or destructive actions."""
import json
from sqlalchemy import select,update
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException
from smart_rules import rules,runs,receipt_state,require_pending,approval_now,receipt_scope
from security import users,Denied
from jobs.worker import PermanentError
from jobs.job_queue import jobs
class Schedule(BaseModel):
    run_id:str=Field(pattern="^[a-f0-9]{32}$")
    preview_digest:str=Field(pattern="^[a-f0-9]{64}$")
    delay_ms:int=Field(ge=0,le=86400000)
def install(app,db,sec,q,auth):
    @app.post("/system/rules/{key}/schedule")
    def schedule(key:str,x:Schedule,req:Request):
        def op(u):
            with db.connect() as c:
                row=app.state.rule_get(c,key)
                sec.require(u,row["library_id"],True)
                receipt=c.execute(select(runs).where(runs.c.id==x.run_id)).mappings().one_or_none()
                if not receipt or (receipt["actor"],receipt["rule_id"],receipt["preview_digest"])!=(u,key,x.preview_digest):
                    raise HTTPException(409,"invalid preview")
                require_pending(app,receipt)
                if approval_now(app)+x.delay_ms>=json.loads(receipt["result"])["expires_at"]:raise HTTPException(409,"approval expires before schedule")
            if app.state.rule_plan(u,row,receipt_scope(receipt))["preview_digest"]!=x.preview_digest:raise HTTPException(409,"preview changed")
            payload={"actor":u,"rule_id":key,"library_id":row["library_id"],"run_id":x.run_id,"preview_digest":x.preview_digest}
            k=q.enqueue("rule:"+x.run_id,"approved_rule",payload,max_attempts=1,delay_ms=x.delay_ms)
            return {"id":k,"state":q.status(k)["state"]}
        return auth(req,"rule_schedule",key,op)
    @app.get("/system/rules/{key}/scheduled")
    def listing(key:str,req:Request):
        def op(u):
            with db.connect() as c:
                row=app.state.rule_get(c,key);sec.require(u,row["library_id"],True)
                recent=list(c.execute(select(jobs).where(jobs.c.kind=="approved_rule").order_by(jobs.c.available_at.desc(),jobs.c.id).limit(2001)).mappings())
            result=[{k:r[k] for k in ("id","state","available_at","error_code")} for r in recent[:2000] if json.loads(r["payload"]).get("rule_id")==key]
            return {"results":result[:100],"truncated":len(recent)>2000 or len(result)>100}
        return auth(req,"rule_schedule_list",key,op)
    @app.post("/system/rules/{key}/scheduled/{job}/cancel")
    def cancel(key:str,job:str,req:Request):
        def op(u):
            with db.connect() as c:
                row=app.state.rule_get(c,key);sec.require(u,row["library_id"],True)
            r=q.status(job)
            if r["kind"]!="approved_rule" or json.loads(r["payload"]).get("rule_id")!=key:raise Denied()
            q.cancel(job)
            return {"id":job,"state":q.status(job)["state"]}
        return auth(req,"rule_schedule_cancel",key,op)
def handler(app):
    db,sec=app.state.db,app.state.sec
    def execute(p):
        u=p["actor"];key=p["rule_id"]
        try:
            with db.connect() as c:
                if not c.execute(select(users.c.active).where(users.c.id==u)).scalar_one_or_none():raise PermanentError()
                row=app.state.rule_get(c,key)
                sec.require(u,row["library_id"],True)
                receipt=c.execute(select(runs).where(runs.c.id==p["run_id"])).mappings().one_or_none()
            if not receipt or (receipt["actor"],receipt["rule_id"],receipt["preview_digest"])!=(u,key,p["preview_digest"]):raise PermanentError()
            if receipt_state(app,receipt)=="EXECUTED":return json.loads(receipt["result"]),None
            require_pending(app,receipt)
            plan=app.state.rule_plan(u,row,receipt_scope(receipt))
            if plan["preview_digest"]!=p["preview_digest"]:raise PermanentError()
        except (Denied,KeyError,HTTPException,ValueError):raise PermanentError()
        result={"run_id":p["run_id"],"changed":len(plan["changes"]),"matched":plan["matched"]}
        def effect(c,job):
            # All rule mutations and receipt commit with fenced job completion.
            require_pending(app,receipt)
            r=c.execute(update(runs).where(runs.c.id==p["run_id"],runs.c.result==receipt["result"]).values(result=json.dumps(result)))
            if r.rowcount!=1:raise RuntimeError("receipt changed")
            app.state.rule_apply(c,row,plan)
        return result,effect
    return execute
