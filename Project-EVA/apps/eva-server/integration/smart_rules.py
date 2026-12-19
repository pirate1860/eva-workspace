"""Manual, bounded, transactional rules; no destructive or arbitrary executable actions."""
import json,hashlib,secrets,time
from sqlalchemy import Table,Column,String,Integer,Text,ForeignKey,select,insert,update,delete
from schema import metadata,docs,placements
from organization import tags,properties
from repository import uid
from security import Denied
from search_engine import parse,execute_query
from pydantic import BaseModel,Field
from typing import Literal
from fastapi import Request,HTTPException
rules=Table("smart_rules",metadata,Column("id",String(36),primary_key=True),Column("library_id",String(36),ForeignKey("libraries.id"),nullable=False),Column("name",String(255),nullable=False),Column("query",String(2048),nullable=False),Column("action",Text,nullable=False),Column("revision",Integer,nullable=False))
runs=Table("rule_runs",metadata,Column("id",String(36),primary_key=True),Column("rule_id",String(36),ForeignKey("smart_rules.id"),nullable=False),Column("actor",String(36),ForeignKey("users.id"),nullable=False),Column("preview_digest",String(64),nullable=False),Column("result",Text,nullable=True))
TABLES=[rules,runs]
# Lifecycle stored in existing result column; legacy NULL receipts fail closed.
APPROVAL_TTL_MS=25*60*60*1000
def approval_now(app):
    return getattr(app.state,"approval_clock",lambda:int(time.time()*1000))()
def pending_receipt(app,scope=None):
    value={"approval_state":"PENDING","expires_at":approval_now(app)+APPROVAL_TTL_MS,"parser_mode":getattr(app.state,"parser_mode","inline")}
    if scope is not None:value["scope"]=scope
    return json.dumps(value)
def receipt_scope(row):
    return json.loads(row["result"]).get("scope")
def receipt_state(app,row):
    if row["result"] is None:return "LEGACY"
    value=json.loads(row["result"])
    if "approval_state" not in value:return "EXECUTED"
    if value["approval_state"]=="PENDING":
        return "PENDING" if approval_now(app)<value["expires_at"] else "EXPIRED"
    return value["approval_state"]
def require_pending(app,row):
    if receipt_state(app,row)!="PENDING":raise HTTPException(409,"approval unavailable")
    if json.loads(row["result"]).get("parser_mode")!=getattr(app.state,"parser_mode","inline"):raise HTTPException(409,"approval processing mode changed")
    guard=getattr(app.state,"approval_scope_guard",None)
    if guard:guard(row)
class Action(BaseModel):
    kind:Literal["add_tag","remove_tag","set_rating","move"]
    value:str=Field(min_length=1,max_length=128)
    source_group_id:str|None=None
class Definition(BaseModel):
    name:str=Field(min_length=1,max_length=255)
    query:str=Field(min_length=1,max_length=2048)
    action:Action|list[Action]
class Edit(Definition):
    expected_revision:int=Field(ge=0)
class Execute(BaseModel):
    run_id:str=Field(pattern=r"^[a-f0-9]{32}$")
    preview_digest:str=Field(pattern=r"^[a-f0-9]{64}$")
def install(app,db,repo,sec,authorized,source=None):
    def get(c,key):
        r=c.execute(select(rules).where(rules.c.id==key)).mappings().one_or_none()
        if r is None:raise Denied()
        return {**dict(r),"action":json.loads(r["action"])}
    def values(x,u,lib):
        try:parse(x.query)
        except ValueError as e:raise HTTPException(400,str(e))
        actions=x.action if isinstance(x.action,list) else [x.action]
        if not 1<=len(actions)<=8:raise HTTPException(400,"action count limit")
        out=[]
        for action in actions:
            a=action.model_dump();a["value"]=a["value"].strip()
            if not x.name.strip() or not a["value"] or chr(0) in a["value"]:raise HTTPException(400,"empty or invalid value")
            if a["kind"]=="set_rating" and a["value"] not in list("012345"):raise HTTPException(400,"invalid rating")
            if a["kind"]=="move":
                if not a["source_group_id"]:raise HTTPException(400,"source required")
                if sec.group(u,a["source_group_id"],True)!=lib or sec.group(u,a["value"],True)!=lib:raise Denied()
            out.append(a)
        return {"name":x.name.strip(),"query":x.query.strip(),"action":json.dumps(out if isinstance(x.action,list) else out[0],sort_keys=True)}
    def plan(u,row,scope=None):
        lib=row["library_id"];sec.require(u,lib,True)
        if scope is not None:
            with db.connect() as c:
                d=c.execute(select(docs).where(docs.c.id==scope["document_id"])).mappings().one_or_none()
            if not d or d["trashed"] or (d["library_id"],d["revision"],d["name"])!=(lib,scope["revision"],scope["name"]):
                raise HTTPException(409,"event document changed")
        q=execute_query(db,sec,u,lib,parse(row["query"]),100,source,eligible={scope["document_id"]} if scope is not None else None)
        if scope is not None and q["body_unavailable"]:raise HTTPException(409,"event body unavailable")
        if q["total"]>100:raise HTTPException(409,"rule match limit 100")
        actions=row["action"] if isinstance(row["action"],list) else [row["action"]];items=[]
        for a in actions:
            if a["kind"]=="move":
                if sec.group(u,a["source_group_id"],True)!=lib or sec.group(u,a["value"],True)!=lib:raise Denied()
        with db.connect() as c:
            for d in q["results"]:
                k=d["id"]
                if isinstance(row["action"],list):
                    old={"tags":sorted(c.execute(select(tags.c.tag).where(tags.c.document_id==k)).scalars()),
                         "rating":c.execute(select(properties.c.rating).where(properties.c.document_id==k)).scalar_one_or_none() or 0,
                         "placements":sorted(c.execute(select(placements.c.group_id).where(placements.c.document_id==k)).scalars())}
                    new=dict(old)
                    for a in actions:
                        if a["kind"]=="add_tag":new["tags"]=sorted(set(new["tags"])|{a["value"]})
                        elif a["kind"]=="remove_tag":new["tags"]=[t for t in new["tags"] if t!=a["value"]]
                        elif a["kind"]=="set_rating":new["rating"]=int(a["value"])
                        elif a["source_group_id"] in new["placements"]:new["placements"]=sorted((set(new["placements"])-{a["source_group_id"]})|{a["value"]})
                        if len(new["tags"])>100:raise HTTPException(409,"rule tag limit 100")
                else:
                    a=actions[0]
                    if a["kind"] in ("add_tag","remove_tag"):
                        old=sorted(c.execute(select(tags.c.tag).where(tags.c.document_id==k)).scalars())
                        new=sorted(set(old)|{a["value"]}) if a["kind"]=="add_tag" else [t for t in old if t!=a["value"]]
                    elif a["kind"]=="set_rating":
                        old=c.execute(select(properties.c.rating).where(properties.c.document_id==k)).scalar_one_or_none() or 0
                        new=int(a["value"])
                    else:
                        old=sorted(c.execute(select(placements.c.group_id).where(placements.c.document_id==k)).scalars())
                        new=sorted((set(old)-{a["source_group_id"]})|{a["value"]}) if a["source_group_id"] in old else old
                    if a["kind"]=="add_tag" and len(new)>100:raise HTTPException(409,"rule tag limit 100")
                if old!=new:items.append({"id":k,"name":d["name"],"revision":d["revision"],"before":old,"after":new})
        payload={"rule":row,"actor":u,"matched":q["total"],"body_unavailable":q["body_unavailable"],"changes":items,"matched_documents":[{"id":d["id"],"revision":d["revision"]} for d in q["results"]]}
        payload["parser_mode"]=getattr(app.state,"parser_mode","inline")
        if scope is not None:payload["scope"]=scope
        digest=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        return {**payload,"preview_digest":digest}
    def apply_plan(c,row,preview):
        for item in preview["changes"]:
            k=item["id"];before=item["before"];after=item["after"];a=row["action"]
            if not isinstance(a,list):
                field="tags" if a["kind"] in ("add_tag","remove_tag") else "rating" if a["kind"]=="set_rating" else "placements"
                before={field:before};after={field:after}
            if "tags" in after and before["tags"]!=after["tags"]:
                c.execute(delete(tags).where(tags.c.document_id==k))
                if after["tags"]:c.execute(insert(tags),[{"document_id":k,"tag":t} for t in after["tags"]])
            if "rating" in after and before["rating"]!=after["rating"]:
                r=c.execute(update(properties).where(properties.c.document_id==k).values(rating=after["rating"]))
                if not r.rowcount:c.execute(insert(properties).values(document_id=k,comment="",rating=after["rating"]))
            if "placements" in after:
                for g in sorted(set(after["placements"])-set(before["placements"])):
                    c.execute(insert(placements).values(document_id=k,group_id=g,library_id=row["library_id"]))
                for g in sorted(set(before["placements"])-set(after["placements"])):
                    c.execute(delete(placements).where(placements.c.document_id==k,placements.c.group_id==g))
    app.state.rule_get=get
    app.state.rule_plan=plan
    app.state.rule_apply=apply_plan
    @app.get("/libraries/{lib}/rules")
    def listing(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c:return [get(c,k) for k in c.execute(select(rules.c.id).where(rules.c.library_id==lib).order_by(rules.c.name,rules.c.id)).scalars()]
        return authorized(req,"rules_list",lib,op)
    @app.post("/libraries/{lib}/rules",status_code=201)
    def create(lib:str,x:Definition,req:Request):
        def op(u):
            sec.require(u,lib,True);k=uid()
            with db.begin() as c:
                c.execute(insert(rules).values(id=k,library_id=lib,revision=0,**values(x,u,lib)))
                return get(c,k)
        return authorized(req,"rule_create",lib,op)
    @app.put("/rules/{key}")
    def edit(key:str,x:Edit,req:Request):
        def op(u):
            with db.begin() as c:
                row=get(c,key);sec.require(u,row["library_id"],True)
                r=c.execute(update(rules).where(rules.c.id==key,rules.c.revision==x.expected_revision).values(**values(x,u,row["library_id"]),revision=x.expected_revision+1))
                if r.rowcount!=1:raise HTTPException(409,"rule changed")
                return get(c,key)
        return authorized(req,"rule_edit",key,op)
    @app.post("/rules/{key}/preview")
    def preview(key:str,req:Request):
        def op(u):
            with db.connect() as c:row=get(c,key)
            p=plan(u,row);rid=secrets.token_hex(16);pending=pending_receipt(app)
            with db.begin() as c:c.execute(insert(runs).values(id=rid,rule_id=key,actor=u,preview_digest=p["preview_digest"],result=pending))
            return {**p,"run_id":rid,"expires_at":json.loads(pending)["expires_at"]}
        return authorized(req,"rule_preview",key,op)
    @app.post("/rules/{key}/execute")
    def execute(key:str,x:Execute,req:Request):
        def op(u):
            with db.connect() as c:
                row=get(c,key);sec.require(u,row["library_id"],True)
                old=c.execute(select(runs).where(runs.c.id==x.run_id)).mappings().one_or_none()
            if not old or (old["actor"],old["rule_id"],old["preview_digest"])!=(u,key,x.preview_digest):raise HTTPException(409,"invalid preview")
            if receipt_state(app,old)=="EXECUTED":return json.loads(old["result"])
            require_pending(app,old)
            preview=plan(u,row,receipt_scope(old))
            if preview["preview_digest"]!=x.preview_digest:raise HTTPException(409,"preview changed")
            result={"run_id":x.run_id,"changed":len(preview["changes"]),"matched":preview["matched"]}
            with db.begin() as c:
                require_pending(app,old)
                changed=c.execute(update(runs).where(runs.c.id==x.run_id,runs.c.result==old["result"]).values(result=json.dumps(result)))
                if changed.rowcount!=1:raise HTTPException(409,"approval changed")
                apply_plan(c,row,preview)
            return result
        return authorized(req,"rule_execute",key,op)
    @app.post("/rules/{key}/revoke")
    def revoke(key:str,x:Execute,req:Request):
        def op(u):
            with db.begin() as c:
                row=get(c,key);sec.require(u,row["library_id"],True)
                old=c.execute(select(runs).where(runs.c.id==x.run_id)).mappings().one_or_none()
                if not old or (old["actor"],old["rule_id"],old["preview_digest"])!=(u,key,x.preview_digest):raise HTTPException(409,"invalid preview")
                state=receipt_state(app,old)
                if state=="REVOKED":return {"run_id":x.run_id,"state":state}
                require_pending(app,old)
                r=c.execute(update(runs).where(runs.c.id==x.run_id,runs.c.result==old["result"]).values(result=json.dumps({"approval_state":"REVOKED"})))
                if r.rowcount!=1:raise HTTPException(409,"approval changed")
                return {"run_id":x.run_id,"state":"REVOKED"}
        return authorized(req,"rule_revoke",key,op)
    @app.get("/rules/{key}/runs")
    def history(key:str,req:Request):
        def op(u):
            with db.connect() as c:
                row=get(c,key);sec.require(u,row["library_id"],True)
                return [v for r in c.execute(select(runs.c.result).where(runs.c.rule_id==key,runs.c.result.is_not(None)).limit(100)).scalars() if "approval_state" not in (v:=json.loads(r))]
        return authorized(req,"rule_history",key,op)
