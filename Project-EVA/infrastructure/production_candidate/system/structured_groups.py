"""Versioned saved metadata queries, compatible with legacy smart groups."""
import json
from sqlalchemy import select,insert,update
from pydantic import BaseModel,Field
from typing import Literal
from fastapi import Request,HTTPException
from smart_groups import smart_groups,STRUCTURED_PREFIX
from metadata_query import Condition,Query,search,predicate
from documents.advanced import fields
from search_engine import parse
from repository import uid,Conflict
class Definition(BaseModel):
    name:str=Field(min_length=1,max_length=255)
    query:str=Field(default="",max_length=2048)
    conditions:list[Condition]=Field(min_length=1,max_length=20)
    match:Literal["all","any"]="all"
class Edit(Definition):
    expected_revision:int=Field(ge=0)
def encode_definition(c,lib,x):
    if not x.name.strip():raise ValueError("empty name")
    if x.query.strip():parse(x.query)
    for cond in x.conditions:
        kind=c.execute(select(fields.c.kind).where(fields.c.id==cond.field_id,fields.c.library_id==lib)).scalar_one_or_none()
        if kind is None:raise KeyError(cond.field_id)
        predicate(kind,cond.op,cond.value)
    value=STRUCTURED_PREFIX+json.dumps(x.model_dump(include={"query","conditions","match"}),ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
    if len(value)>2048:raise ValueError("saved query length limit")
    return {"name":x.name.strip(),"query":value}
def decode(row):
    if not row["query"].startswith(STRUCTURED_PREFIX):raise Conflict("not a structured group")
    return Query.model_validate_json(row["query"][len(STRUCTURED_PREFIX):])
def install(app,db,sec,auth,source):
    def get(c,key):
        row=c.execute(select(smart_groups).where(smart_groups.c.id==key)).mappings().one_or_none()
        if row is None:raise KeyError(key)
        return dict(row)
    def results(u,row,limit):
        x=decode(row);x.limit=limit
        return search(db,sec,u,row["library_id"],x,source)
    app.state.structured_group_results=results
    @app.post("/system/libraries/{lib}/structured-groups",status_code=201)
    def create(lib:str,x:Definition,req:Request):
        def op(u):
            sec.require(u,lib,True)
            with db.begin() as c:
                row={"id":uid(),"library_id":lib,"revision":0,**encode_definition(c,lib,x)}
                c.execute(insert(smart_groups).values(**row))
                return row
        return auth(req,"structured_group_create",lib,op)
    @app.get("/system/structured-groups/{key}")
    def detail(key:str,req:Request):
        def op(u):
            with db.connect() as c:row=get(c,key)
            sec.require(u,row["library_id"])
            return {"id":key,"name":row["name"],"revision":row["revision"],**decode(row).model_dump(exclude={"limit","offset"})}
        return auth(req,"structured_group_read",key,op)
    @app.put("/system/structured-groups/{key}")
    def edit(key:str,x:Edit,req:Request):
        def op(u):
            with db.begin() as c:
                row=get(c,key);sec.require(u,row["library_id"],True);decode(row)
                new=encode_definition(c,row["library_id"],x)
                r=c.execute(update(smart_groups).where(smart_groups.c.id==key,smart_groups.c.revision==x.expected_revision).values(**new,revision=x.expected_revision+1))
                if r.rowcount!=1:raise Conflict("definition changed")
                return get(c,key)
        return auth(req,"structured_group_edit",key,op)
