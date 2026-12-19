"""Single-event, actor-owned, preview-only subscriptions for local SQLite automation."""
import json,hashlib,time
from sqlalchemy import select,insert,update,func
from fastapi import Request,HTTPException
from pydantic import BaseModel,Field
from jobs.job_queue import jobs,uid,encoded
from jobs.worker import PermanentError
from smart_rules import runs,pending_receipt,require_pending,receipt_scope
from security import Denied
from schema import docs
class Subscribe(BaseModel):
    request_id:str=Field(pattern="^[a-f0-9]{32}$")
    expected_revision:int=Field(ge=0)
    duration_minutes:int=Field(ge=1,le=1440)
def install(app,db,sec,q,auth,enabled):
    @app.post("/system/rules/{key}/event-subscriptions")
    def subscribe(key:str,x:Subscribe,req:Request):
        def op(u):
            if not enabled:raise HTTPException(409,"local automation required")
            with q.tx() as c:
                r=app.state.rule_get(c,key);sec.require(u,r["library_id"],True)
                if r["revision"]!=x.expected_revision:raise HTTPException(409,"rule changed")
                dedup="event-sub:"+hashlib.sha256((u+":"+x.request_id).encode()).hexdigest()
                old=c.execute(select(jobs).where(jobs.c.dedup_key==dedup)).mappings().one_or_none()
                if old:
                    v=json.loads(old["payload"])
                    if (v["rule_id"],v["rule_revision"],v["duration_minutes"])!=(key,x.expected_revision,x.duration_minutes):raise HTTPException(409,"request reused")
                    return {"id":old["id"],"expires_at":v["expires_at"]}
                now=int(time.time()*1000)
                active=c.execute(select(jobs).where(jobs.c.kind=="event_subscription",jobs.c.state=="SUCCEEDED")).mappings()
                count=0
                for j in active:
                    v=json.loads(j["payload"])
                    if v["expires_at"]>now and not c.execute(select(jobs.c.id).where(jobs.c.dedup_key=="event:"+j["id"])).scalar_one_or_none():count+=1
                if count>=20:raise HTTPException(409,"active subscription limit")
                payload={"actor":u,"rule_id":key,"rule_revision":r["revision"],"library_id":r["library_id"],"duration_minutes":x.duration_minutes,"expires_at":now+x.duration_minutes*60000}
                row=dict(id=uid(),dedup_key=dedup,kind="event_subscription",payload=encoded(payload),state="SUCCEEDED",priority=0,initial_delay=0,available_at=now,attempt=1,max_attempts=1,result=encoded({"registered":True}))
                c.execute(insert(jobs).values(**row));q.event(c,row,"SUCCEEDED","subscription_registered",now)
                return {"id":row["id"],"expires_at":payload["expires_at"]}
        return auth(req,"event_subscribe",key,op)
    @app.get("/system/rules/{key}/event-subscriptions")
    def listing(key:str,req:Request):
        def op(u):
            with db.connect() as c:
                r=app.state.rule_get(c,key);sec.require(u,r["library_id"],True)
                recent=list(c.execute(select(jobs).where(jobs.c.kind=="event_subscription").order_by(jobs.c.available_at.desc(),jobs.c.id).limit(2001)).mappings())
                out=[]
                for j in recent[:2000]:
                    p=json.loads(j["payload"])
                    if p["actor"]!=u or p["rule_id"]!=key:continue
                    child=c.execute(select(jobs).where(jobs.c.dedup_key=="event:"+j["id"])).mappings().one_or_none()
                    outcome=None
                    if child and child["state"]=="SUCCEEDED":
                        receipt=json.loads(child["result"])
                        outcome=receipt.get("outcome","PREVIEW_READY")
                    out.append({"id":j["id"],"expires_at":p["expires_at"],"state":child["state"] if child else ("CANCELLED" if j["state"]=="CANCELLED" else "EXPIRED" if p["expires_at"]<=int(time.time()*1000) else "WAITING"),"job_id":child["id"] if child else None,"outcome":outcome})
                return {"results":out[:100],"truncated":len(recent)>2000 or len(out)>100}
        return auth(req,"event_list",key,op)
    @app.post("/system/rules/{key}/event-subscriptions/{subscription}/cancel")
    def cancel(key:str,subscription:str,req:Request):
        def op(u):
            with q.tx() as c:
                r=app.state.rule_get(c,key);sec.require(u,r["library_id"],True)
                j=c.execute(select(jobs).where(jobs.c.id==subscription,jobs.c.kind=="event_subscription")).mappings().one_or_none()
                if not j:raise Denied()
                p=json.loads(j["payload"])
                if p["actor"]!=u or p["rule_id"]!=key:raise Denied()
                if c.execute(select(jobs.c.id).where(jobs.c.dedup_key=="event:"+subscription)).scalar_one_or_none():
                    raise HTTPException(409,"subscription consumed")
                if j["state"]=="CANCELLED":return {"id":subscription,"state":"CANCELLED"}
                if j["state"]!="SUCCEEDED":raise HTTPException(409,"subscription unavailable")
                q._transition(c,j,"CANCELLED","subscription_cancelled",q.now(c),result=None,error_code="subscription_cancelled")
                return {"id":subscription,"state":"CANCELLED"}
        return auth(req,"event_cancel",key,op)
    @app.get("/system/rules/{key}/event-subscriptions/{job}/preview")
    def preview(key:str,job:str,req:Request):
        def op(u):
            with db.connect() as c:
                r=app.state.rule_get(c,key);sec.require(u,r["library_id"],True)
                j=c.execute(select(jobs).where(jobs.c.id==job,jobs.c.kind=="event_review")).mappings().one_or_none()
                if not j:raise Denied()
                p=json.loads(j["payload"])
                if p["actor"]!=u or p["rule_id"]!=key:raise Denied()
                if j["state"]!="SUCCEEDED":raise HTTPException(409,"preview unavailable")
                result=json.loads(j["result"])
                receipt=c.execute(select(runs).where(runs.c.id==result.get("run_id"))).mappings().one_or_none()
                if not receipt or (receipt["actor"],receipt["rule_id"],receipt["preview_digest"])!=(u,key,result.get("preview_digest")):raise HTTPException(409,"preview unavailable")
                require_pending(app,receipt)
            scope=receipt_scope(receipt)
            if scope is None:raise HTTPException(409,"legacy event preview; subscribe again")
            plan=app.state.rule_plan(u,r,scope)
            if plan["preview_digest"]!=receipt["preview_digest"]:raise HTTPException(409,"preview changed")
            return {**plan,"run_id":receipt["id"],"expires_at":json.loads(receipt["result"])["expires_at"]}
        return auth(req,"event_preview",key,op)
def handler(app):
    db,sec=app.state.db,app.state.sec
    def execute(p):
        from automation import authorize
        u,key=p["actor"],p["rule_id"]
        try:
            authorize(db,sec,u,p["document_id"])
            with db.connect() as c:
                r=app.state.rule_get(c,key)
                d=c.execute(select(docs).where(docs.c.id==p["document_id"])).mappings().one_or_none()
                sub=c.execute(select(jobs).where(jobs.c.id==p["subscription_id"],jobs.c.kind=="event_subscription")).mappings().one_or_none()
            if not sub or sub["state"]!="SUCCEEDED":raise PermanentError()
            v=json.loads(sub["payload"])
            if (v["actor"],v["rule_id"],v["rule_revision"],v["library_id"])!=(u,key,p["rule_revision"],p["library_id"]):raise PermanentError()
            if not d or d["trashed"] or (d["library_id"],d["revision"],d["name"])!=(p["library_id"],p["revision"],p["name"]):raise PermanentError()
            if (r["library_id"],r["revision"])!=(p["library_id"],p["rule_revision"]):raise PermanentError()
            with db.connect() as c:
                upstream=c.execute(select(jobs).where(jobs.c.id==p.get("extraction_job_id"),jobs.c.kind=="extract_body")).mappings().one_or_none()
                if not upstream:return {"outcome":"BODY_UNAVAILABLE"},None
                upstream_payload=json.loads(upstream["payload"])
                if any(upstream_payload[k]!=p[k] for k in ("document_id","actor","revision","name")):raise PermanentError()
                if upstream["state"]!="SUCCEEDED":return {"outcome":"BODY_UNAVAILABLE"},None
                if json.loads(upstream["result"]).get("outcome") not in ("READY","EMPTY"):return {"outcome":"BODY_UNAVAILABLE"},None
                ocr=c.execute(select(jobs).where(jobs.c.dedup_key=="chain:"+upstream["id"]+":auto_ocr")).mappings().one_or_none()
                if ocr:
                    if ocr["kind"]!="auto_ocr" or ocr["state"]!="SUCCEEDED":return {"outcome":"BODY_UNAVAILABLE"},None
                    body=app.state.text_source(c,p["document_id"])
                    if not body or body.get("state")!="READY":return {"outcome":"BODY_UNAVAILABLE"},None
            scope={k:p[k] for k in ("document_id","revision","name")}
            try:plan=app.state.rule_plan(u,r,scope)
            except HTTPException as exc:
                if exc.status_code==409 and exc.detail=="event body unavailable":
                    return {"outcome":"BODY_UNAVAILABLE"},None
                raise
            if p["document_id"] not in {x["id"] for x in plan["matched_documents"]}:return {"outcome":"NO_MATCH"},None
        except (Denied,KeyError,HTTPException,ValueError):raise PermanentError()
        rid=hashlib.sha256(("event:"+p["subscription_id"]).encode()).hexdigest()[:32]
        result={"run_id":rid,"preview_digest":plan["preview_digest"],"matched":plan["matched"],"changed":len(plan["changes"]),"approval_required":True}
        def effect(c,job):
            c.execute(insert(runs).values(id=rid,rule_id=key,actor=u,preview_digest=plan["preview_digest"],result=pending_receipt(app,scope)))
        return result,effect
    return execute

def scope_guard(db,row):
    # Filter in SQL instead of transferring all historical event receipts to Python.
    # No expression index yet: the database may still scan history.
    scope=receipt_scope(row)
    with db.connect() as c:
        q=select(jobs.c.payload,jobs.c.result).where(jobs.c.kind=="event_review",jobs.c.state=="SUCCEEDED")
        if c.dialect.name=="sqlite":
            q=q.where(func.json_extract(jobs.c.result,"$.run_id")==row["id"]).limit(2)
        elif c.dialect.name=="postgresql":
            from sqlalchemy import cast
            from sqlalchemy.dialects.postgresql import JSONB
            q=q.where(cast(jobs.c.result,JSONB)["run_id"].astext==row["id"]).limit(2)
        matches=[j for j in c.execute(q).mappings() if json.loads(j["result"]).get("run_id")==row["id"]]
        if len(matches)>1:raise HTTPException(409,"ambiguous event approval provenance")
        if matches:
            p=json.loads(matches[0]["payload"])
            if scope!={k:p[k] for k in ("document_id","revision","name")}:
                raise HTTPException(409,"event approval scope unavailable")
            return
    if scope is not None:raise HTTPException(409,"event approval provenance unavailable")
