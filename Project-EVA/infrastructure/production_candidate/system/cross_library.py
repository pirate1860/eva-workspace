"""Bounded federated search and explicit additive classification."""
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException
from sqlalchemy import select,insert
from schema import docs,placements
from repository import Conflict
from search_engine import parse,norm,execute_query
from intelligence import recommend
class Search(BaseModel):
    library_ids:list[str]=Field(min_length=1,max_length=5)
    query:str=Field(min_length=1,max_length=2048)
    limit:int=Field(default=50,ge=1,le=100)
    offset:int=Field(default=0,ge=0,le=1000)
class Classification(BaseModel):
    group_id:str
    expected_revision:int=Field(ge=0)
def install(app,db,repo,sec,auth,source):
    @app.post("/system/search-libraries")
    def federated(x:Search,req:Request):
        def op(u):
            if len(set(x.library_ids))!=len(x.library_ids):raise ValueError("duplicate library")
            ast=parse(x.query)
            for lib in x.library_ids:sec.require(u,lib)
            # Bound aggregate active corpus; use existing deterministic reference semantics.
            with db.connect() as c:
                ids=list(c.execute(select(docs.c.id).where(docs.c.library_id.in_(x.library_ids),docs.c.trashed==False).limit(1001)).scalars())
            if len(ids)>1000:raise HTTPException(409,"federated corpus limit")
            results=[];total=missing=examined=0
            for lib in x.library_ids:
                r=execute_query(db,sec,u,lib,ast,1000,source)
                total+=r["total"];missing+=r["body_unavailable"];examined+=r["examined"]
                results.extend({**d,"library_id":lib} for d in r["results"])
            results.sort(key=lambda d:(-d["score"],norm(d["name"]),d["id"]))
            return {"results":results[x.offset:x.offset+x.limit],"total":total,"examined":examined,"body_unavailable":missing,"mode":"federated-reference","offset":x.offset}
        return auth(req,"federated_search","selected_libraries",op)
    @app.post("/system/documents/{key}/classify")
    def classify(key:str,x:Classification,req:Request):
        def op(u):
            lib=sec.document(u,key,True)
            if sec.group(u,x.group_id,True)!=lib:raise KeyError(x.group_id)
            with db.begin() as c:
                d=repo._doc(c,key,lock=True)
                if d["revision"]!=x.expected_revision:raise Conflict("stale revision")
                existing=c.execute(select(placements).where(placements.c.document_id==key,placements.c.group_id==x.group_id)).first()
                if existing:return {"document_id":key,"group_id":x.group_id,"created":False}
            # Recompute recommendation before accepting a new placement.
            suggestions=recommend(db,sec,u,key,30,source)["classifications"]
            if x.group_id not in {g["id"] for g in suggestions}:raise Conflict("recommendation changed")
            with db.begin() as c:
                d=repo._doc(c,key,lock=True)
                if d["revision"]!=x.expected_revision:raise Conflict("stale revision")
                if not c.execute(select(placements).where(placements.c.document_id==key,placements.c.group_id==x.group_id)).first():
                    c.execute(insert(placements).values(document_id=key,group_id=x.group_id,library_id=lib))
                    return {"document_id":key,"group_id":x.group_id,"created":True}
                return {"document_id":key,"group_id":x.group_id,"created":False}
        return auth(req,"classify_add_placement",key,op)
