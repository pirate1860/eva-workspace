"""Experimental API, no auth; do not expose on a network."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError, NoResultFound
from repository import Conflict
class NewDocument(BaseModel):
    library_id:str
    group_id:str
    name:str=Field(min_length=1,max_length=255)
    text:str
class Edit(BaseModel):
    text:str
    expected_revision:int=Field(ge=0)
class Placement(BaseModel):
    group_id:str
def create_app(repo):
    app=FastAPI(title="EVA Persistence Lab",version="0.0.5")
    def call(fn,*args):
        try: return fn(*args)
        except (KeyError,NoResultFound): raise HTTPException(404,"object not found")
        except (Conflict,IntegrityError): raise HTTPException(409,"state or constraint conflict")
    @app.post("/documents",status_code=201)
    def create(x:NewDocument):
        return {"id":call(repo.create,x.library_id,x.group_id,x.name,x.text.encode())}
    @app.get("/documents/{id}")
    def get(id:str):
        return {"document":call(repo.info,id),"text":call(repo.read,id).decode()}
    @app.put("/documents/{id}/content")
    def edit(id:str,x:Edit):
        return {"revision":call(repo.edit,id,x.text.encode(),x.expected_revision)}
    @app.post("/documents/{id}/replicate")
    def replicate(id:str,x:Placement):
        call(repo.replicate,id,x.group_id); return {"ok":True}
    @app.post("/documents/{id}/duplicate",status_code=201)
    def duplicate(id:str,x:Placement):
        return {"id":call(repo.duplicate,id,x.group_id)}
    @app.delete("/documents/{id}/placements/{group_id}")
    def remove(id:str,group_id:str):
        call(repo.remove,id,group_id); return {"ok":True}
    @app.post("/documents/{id}/restore")
    def restore(id:str,x:Placement):
        call(repo.restore,id,x.group_id); return {"ok":True}
    return app
