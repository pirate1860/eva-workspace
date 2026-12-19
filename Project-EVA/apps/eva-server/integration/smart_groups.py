"""Persistent saved queries; membership is computed, never stored as placements."""
from sqlalchemy import Table,Column,String,Integer,ForeignKey,select,insert,update,delete,CheckConstraint
from schema import metadata
from repository import uid
from security import Denied
from search_engine import parse,execute_query
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException,Query

smart_groups=Table("smart_groups",metadata,
    Column("id",String(36),primary_key=True),
    Column("library_id",String(36),ForeignKey("libraries.id"),nullable=False),
    Column("name",String(255),nullable=False),
    Column("query",String(2048),nullable=False),
    Column("revision",Integer,nullable=False),
    CheckConstraint("revision >= 0"))
TABLES=[smart_groups]
class Definition(BaseModel):
    name:str=Field(min_length=1,max_length=255)
    query:str=Field(min_length=1,max_length=2048)
class Edit(Definition):
    expected_revision:int=Field(ge=0)
def validate(x):
    if not x.name.strip():raise HTTPException(400,"empty name")
    if x.query.strip().startswith(STRUCTURED_PREFIX):raise HTTPException(400,"reserved query prefix")
    try:parse(x.query)
    except ValueError as e:raise HTTPException(400,str(e))
    return {"name":x.name.strip(),"query":x.query.strip()}
STRUCTURED_PREFIX="eva-metadata-v1:"
def install(app,db,repo,sec,authorized,source=None):
    def get(c,key):
        row=c.execute(select(smart_groups).where(smart_groups.c.id==key)).mappings().one_or_none()
        if row is None:raise Denied()
        return dict(row)
    @app.get("/libraries/{lib}/smart-groups")
    def listing(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c:return [dict(r) for r in c.execute(select(smart_groups).where(smart_groups.c.library_id==lib).order_by(smart_groups.c.name,smart_groups.c.id)).mappings()]
        return authorized(req,"smart_group_list",lib,op)
    @app.post("/libraries/{lib}/smart-groups",status_code=201)
    def create(lib:str,x:Definition,req:Request):
        def op(u):
            sec.require(u,lib,True);values=validate(x)
            row={"id":uid(),"library_id":lib,"revision":0,**values}
            with db.begin() as c:c.execute(insert(smart_groups).values(**row))
            return row
        return authorized(req,"smart_group_create",lib,op)
    @app.get("/smart-groups/{key}")
    def detail(key:str,req:Request):
        def op(u):
            with db.connect() as c:row=get(c,key)
            sec.require(u,row["library_id"]);return row
        return authorized(req,"smart_group_read",key,op)
    @app.put("/smart-groups/{key}")
    def edit(key:str,x:Edit,req:Request):
        def op(u):
            with db.begin() as c:
                row=get(c,key);sec.require(u,row["library_id"],True)
                if row["query"].startswith(STRUCTURED_PREFIX):raise HTTPException(409,"use structured smart group editor")
                values=validate(x)
                result=c.execute(update(smart_groups).where(smart_groups.c.id==key,smart_groups.c.revision==x.expected_revision).values(**values,revision=x.expected_revision+1))
                if result.rowcount!=1:raise HTTPException(409,"definition changed")
                return get(c,key)
        return authorized(req,"smart_group_edit",key,op)
    @app.delete("/smart-groups/{key}")
    def remove(key:str,req:Request,expected_revision:int=Query(ge=0)):
        def op(u):
            with db.begin() as c:
                row=get(c,key);sec.require(u,row["library_id"],True)
                result=c.execute(delete(smart_groups).where(smart_groups.c.id==key,smart_groups.c.revision==expected_revision))
                if result.rowcount!=1:raise HTTPException(409,"definition changed")
            return {"ok":True}
        return authorized(req,"smart_group_delete",key,op)
    @app.get("/smart-groups/{key}/results")
    def results(key:str,req:Request,limit:int=Query(default=50,ge=1,le=100)):
        def op(u):
            with db.connect() as c:row=get(c,key)
            sec.require(u,row["library_id"])
            if row["query"].startswith(STRUCTURED_PREFIX):
                handler=getattr(app.state,"structured_group_results",None)
                if handler is None:raise HTTPException(409,"structured query requires unified system")
                return {"definition":row,**handler(u,row,limit)}
            return {"definition":row,**execute_query(db,sec,u,row["library_id"],parse(row["query"]),limit,source)}
        return authorized(req,"smart_group_results",key,op)
