"""Organization candidate: tree groups, placement moves, shared tags and personal favorites."""
from sqlalchemy import Table, Column, String, Integer, ForeignKey, ForeignKeyConstraint, CheckConstraint, UniqueConstraint, select, insert, update, delete
from sqlalchemy.exc import IntegrityError
from schema import metadata,groups,docs,placements,libraries
from security import users,Denied
from repository import uid,Conflict
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException

parents=Table("group_parents",metadata,
    Column("group_id",String(36),primary_key=True),
    Column("parent_id",String(36),nullable=False),
    Column("library_id",String(36),nullable=False),
    ForeignKeyConstraint(["group_id","library_id"],["groups.id","groups.library_id"]),
    ForeignKeyConstraint(["parent_id","library_id"],["groups.id","groups.library_id"]),
    CheckConstraint("group_id <> parent_id"))
tags=Table("document_tags",metadata,
    Column("document_id",String(36),ForeignKey("documents.id"),primary_key=True),
    Column("tag",String(128),primary_key=True))
favorites=Table("favorites",metadata,
    Column("user_id",String(36),ForeignKey("users.id"),primary_key=True),
    Column("document_id",String(36),ForeignKey("documents.id"),primary_key=True))
properties=Table("document_properties",metadata,
    Column("document_id",String(36),ForeignKey("documents.id"),primary_key=True),
    Column("comment",String(4096),nullable=False),
    Column("rating",Integer,nullable=False),CheckConstraint("rating between 0 and 5"))
TABLES=[parents,tags,favorites,properties]

class Name(BaseModel):
    name:str=Field(min_length=1,max_length=255)
class NewGroup(Name):
    parent_id:str|None=None
class Parent(BaseModel):
    parent_id:str|None=None
class Move(BaseModel):
    source_group_id:str
    target_group_id:str
class Tags(BaseModel):
    tags:list[str]=Field(max_length=100)
class Favorite(BaseModel):
    favorite:bool
class Properties(BaseModel):
    comment:str=Field(max_length=4096)
    rating:int=Field(ge=0,le=5)

def install(app,db,repo,sec,authorized):
    def run(req,action,target,fn):
        try:return authorized(req,action,target,fn)
        except (Conflict,IntegrityError):raise HTTPException(409,"state conflict")
        except ValueError:raise HTTPException(400,"invalid request")
    def name(s):
        s=s.strip()
        if not s:raise ValueError("empty name")
        return s
    def active(c,key):
        return repo._doc(c,key)
    def set_parent(c,key,lib,parent):
        if parent is not None:
            row=c.execute(select(groups.c.library_id).where(groups.c.id==parent)).scalar_one_or_none()
            if row!=lib:raise Denied()
            seen={key};cursor=parent
            while cursor is not None:
                if cursor in seen:raise Conflict("cycle")
                seen.add(cursor)
                cursor=c.execute(select(parents.c.parent_id).where(parents.c.group_id==cursor)).scalar_one_or_none()
        c.execute(delete(parents).where(parents.c.group_id==key))
        if parent is not None:c.execute(insert(parents).values(group_id=key,parent_id=parent,library_id=lib))
    @app.get("/libraries/{lib}/tree")
    def tree(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c:
                q=select(groups.c.id,groups.c.name,parents.c.parent_id).outerjoin(parents,groups.c.id==parents.c.group_id).where(groups.c.library_id==lib).order_by(groups.c.name,groups.c.id)
                return [dict(r) for r in c.execute(q).mappings()]
        return run(req,"tree",lib,op)
    @app.post("/libraries/{lib}/groups",status_code=201)
    def create_group(lib:str,x:NewGroup,req:Request):
        def op(u):
            sec.require(u,lib,True)
            key=uid()
            with db.begin() as c:
                c.execute(insert(groups).values(id=key,library_id=lib,name=name(x.name)))
                set_parent(c,key,lib,x.parent_id)
            return {"id":key}
        return run(req,"create_group",lib,op)
    @app.put("/groups/{key}/parent")
    def move_group(key:str,x:Parent,req:Request):
        def op(u):
            lib=sec.group(u,key,True)
            with db.begin() as c:set_parent(c,key,lib,x.parent_id)
            return {"ok":True}
        return run(req,"move_group",key,op)
    @app.put("/groups/{key}/name")
    def rename_group(key:str,x:Name,req:Request):
        def op(u):
            sec.group(u,key,True)
            with db.begin() as c:c.execute(update(groups).where(groups.c.id==key).values(name=name(x.name)))
            return {"ok":True}
        return run(req,"rename_group",key,op)
    @app.put("/documents/{key}/name")
    def rename_doc(key:str,x:Name,req:Request):
        def op(u):
            sec.document(u,key,True)
            with db.begin() as c:
                active(c,key);c.execute(update(docs).where(docs.c.id==key).values(name=name(x.name)))
            return {"ok":True}
        return run(req,"rename_document",key,op)
    @app.post("/documents/{key}/move")
    def move_doc(key:str,x:Move,req:Request):
        def op(u):
            lib=sec.document(u,key,True)
            if sec.group(u,x.source_group_id,True)!=lib or sec.group(u,x.target_group_id,True)!=lib:raise Denied()
            with db.begin() as c:
                active(c,key)
                def exists(g):return c.execute(select(placements).where(placements.c.document_id==key,placements.c.group_id==g)).first() is not None
                if not exists(x.source_group_id):raise KeyError("source")
                if x.source_group_id!=x.target_group_id:
                    if not exists(x.target_group_id):c.execute(insert(placements).values(document_id=key,group_id=x.target_group_id,library_id=lib))
                    c.execute(delete(placements).where(placements.c.document_id==key,placements.c.group_id==x.source_group_id))
            return {"ok":True}
        return run(req,"move_document",key,op)
    @app.get("/documents/{key}/organization")
    def info(key:str,req:Request):
        def op(u):
            sec.document(u,key)
            with db.connect() as c:
                ts=list(c.execute(select(tags.c.tag).where(tags.c.document_id==key).order_by(tags.c.tag)).scalars())
                fav=c.execute(select(favorites).where(favorites.c.user_id==u,favorites.c.document_id==key)).first() is not None
                prop=c.execute(select(properties.c.comment,properties.c.rating).where(properties.c.document_id==key)).mappings().one_or_none()
                return {"tags":ts,"favorite":fav,"comment":prop["comment"] if prop else "","rating":prop["rating"] if prop else 0}
        return run(req,"organization",key,op)
    @app.put("/documents/{key}/tags")
    def tag_doc(key:str,x:Tags,req:Request):
        def op(u):
            sec.document(u,key,True)
            vals=sorted(set(t.strip() for t in x.tags))
            if any(not t or len(t)>128 for t in vals):raise ValueError("invalid tag")
            with db.begin() as c:
                active(c,key);c.execute(delete(tags).where(tags.c.document_id==key))
                if vals:c.execute(insert(tags),[{"document_id":key,"tag":t} for t in vals])
            return {"tags":vals}
        return run(req,"set_tags",key,op)
    @app.put("/documents/{key}/favorite")
    def favorite_doc(key:str,x:Favorite,req:Request):
        def op(u):
            sec.document(u,key)
            with db.begin() as c:
                active(c,key)
                c.execute(delete(favorites).where(favorites.c.user_id==u,favorites.c.document_id==key))
                if x.favorite:c.execute(insert(favorites).values(user_id=u,document_id=key))
            return {"favorite":x.favorite}
        return run(req,"set_favorite",key,op)
    @app.get("/libraries/{lib}/favorites")
    def list_favorites(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c:return [dict(r) for r in c.execute(select(docs).join(favorites,favorites.c.document_id==docs.c.id).where(docs.c.library_id==lib,docs.c.trashed==False,favorites.c.user_id==u)).mappings()]
        return run(req,"list_favorites",lib,op)
    @app.put("/documents/{key}/properties")
    def props(key:str,x:Properties,req:Request):
        def op(u):
            sec.document(u,key,True)
            with db.begin() as c:
                active(c,key);c.execute(delete(properties).where(properties.c.document_id==key))
                c.execute(insert(properties).values(document_id=key,comment=x.comment,rating=x.rating))
            return {"ok":True}
        return run(req,"set_properties",key,op)
