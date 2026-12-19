"""Typed, bounded metadata search and exact tag management."""
import json
from typing import Any,Literal
from sqlalchemy import select,insert,delete,and_
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException
from schema import docs
from organization import tags
from documents.advanced import fields,values,encode
from search_engine import execute_query,parse,norm
from repository import Conflict
import hashlib
class Condition(BaseModel):
    field_id:str
    op:Literal["eq","ne","lt","le","gt","ge","contains","exists","missing"]
    value:Any=None
class Query(BaseModel):
    query:str=Field(default="",max_length=2048)
    conditions:list[Condition]=Field(default_factory=list,max_length=20)
    match:Literal["all","any"]="all"
    limit:int=Field(default=50,ge=1,le=100)
    offset:int=Field(default=0,ge=0,le=1000)
class TagChange(BaseModel):
    old:str=Field(min_length=1,max_length=128)
    new:str|None=Field(default=None,max_length=128)
class TagApply(TagChange):
    digest:str=Field(pattern="^[a-f0-9]{64}$")
def predicate(kind,op,v):
    if op in ("exists","missing"):
        if v is not None:raise ValueError("value not allowed")
        return lambda x:(x is not None) if op=="exists" else (x is None)
    if op=="contains" and kind!="text":raise ValueError("contains requires text")
    if op in ("lt","le","gt","ge") and kind not in ("number","date"):raise ValueError("ordered comparison requires number or date")
    encode(kind,v)
    def test(x):
        if x is None:return False
        encode(kind,x)
        if op=="eq":return x==v
        if op=="ne":return x!=v
        if op=="contains":return norm(v) in norm(x)
        if op=="lt":return x<v
        if op=="le":return x<=v
        if op=="gt":return x>v
        return x>=v
    return test
def search(db,sec,u,lib,x,source):
    sec.require(u,lib)
    ast=parse(x.query) if x.query.strip() else None
    with db.connect() as c:
        ids=list(c.execute(select(docs.c.id).where(docs.c.library_id==lib,docs.c.trashed==False).limit(1001)).scalars())
        if len(ids)>1000:raise HTTPException(409,"reference search limit")
        checks=[]
        for cond in x.conditions:
            f=c.execute(select(fields).where(fields.c.id==cond.field_id,fields.c.library_id==lib)).mappings().one_or_none()
            if not f:raise KeyError(cond.field_id)
            test=predicate(f["kind"],cond.op,cond.value)
            data={r.document_id:json.loads(r.value) for r in c.execute(select(values.c.document_id,values.c.value).join(docs,docs.c.id==values.c.document_id).where(values.c.field_id==cond.field_id,values.c.value.is_not(None),docs.c.library_id==lib,docs.c.trashed==False))}
            checks.append({k for k in ids if test(data.get(k))})
        eligible=set(ids)
        if checks:eligible=(set.intersection(*checks) if x.match=="all" else set.union(*checks))
    result=execute_query(db,sec,u,lib,ast,x.limit,source,eligible,x.offset)
    return {**result,"metadata_matched":len(eligible),"offset":x.offset}
def tag_plan(c,lib,u,x):
    old=x.old;new=x.new.strip() if x.new is not None else None
    if new is not None and (not new or chr(0) in new):raise ValueError("invalid tag")
    rows=list(c.execute(select(docs.c.id,docs.c.revision).join(tags,tags.c.document_id==docs.c.id).where(docs.c.library_id==lib,docs.c.trashed==False,tags.c.tag==old).order_by(docs.c.id).limit(1001)))
    if len(rows)>1000:raise HTTPException(409,"tag operation limit")
    items=[]
    for k,rev in rows:
        before=sorted(c.execute(select(tags.c.tag).where(tags.c.document_id==k)).scalars())
        after=sorted((set(before)-{old})|({new} if new is not None else set()))
        items.append({"id":k,"revision":rev,"before":before,"after":after})
    digest=hashlib.sha256(json.dumps({"library":lib,"actor":u,"old":old,"new":new,"items":items},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return {"digest":digest,"items":items,"changed":sum(i["before"]!=i["after"] for i in items)}
def install(app,db,repo,sec,auth,source):
    @app.post("/system/libraries/{lib}/metadata-search")
    def metadata_search(lib:str,x:Query,req:Request):
        return auth(req,"metadata_search",lib,lambda u:search(db,sec,u,lib,x,source))
    @app.get("/system/libraries/{lib}/tags")
    def inventory(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            from sqlalchemy import func
            with db.connect() as c:
                q=select(tags.c.tag,func.count().label("count")).join(docs,docs.c.id==tags.c.document_id).where(docs.c.library_id==lib,docs.c.trashed==False).group_by(tags.c.tag).order_by(tags.c.tag).limit(1001)
                rows=[dict(r) for r in c.execute(q).mappings()]
                return {"results":rows[:1000],"truncated":len(rows)>1000}
        return auth(req,"tag_inventory",lib,op)
    @app.post("/system/libraries/{lib}/tags/preview")
    def preview(lib:str,x:TagChange,req:Request):
        def op(u):
            sec.require(u,lib,True)
            with db.connect() as c:return tag_plan(c,lib,u,x)
        return auth(req,"tag_preview",lib,op)
    @app.post("/system/libraries/{lib}/tags/apply")
    def apply(lib:str,x:TagApply,req:Request):
        def op(u):
            sec.require(u,lib,True)
            with db.begin() as c:
                p=tag_plan(c,lib,u,x)
                if p["digest"]!=x.digest:raise Conflict("preview changed")
                for i in p["items"]:
                    if i["before"]==i["after"]:continue
                    c.execute(delete(tags).where(tags.c.document_id==i["id"]))
                    if i["after"]:c.execute(insert(tags),[{"document_id":i["id"],"tag":t} for t in i["after"]])
                return {"changed":p["changed"]}
        return auth(req,"tag_apply",lib,op)
