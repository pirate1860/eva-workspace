"""Authorized test facade over prior labs, single-process only."""
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import Response, JSONResponse
from pydantic import BaseModel,Field
from sqlalchemy.exc import IntegrityError,NoResultFound
from sqlalchemy import select
from repository import Conflict
from security import Unauthorized,Denied
from schema import docs,versions,blobs,libraries,groups
from security import grants
from storage import keypath
from ranges import byte_range,Unsatisfiable
class Login(BaseModel):
    username:str=Field(max_length=128)
    password:str=Field(max_length=256)
class Create(BaseModel):
    library_id:str
    group_id:str
    name:str=Field(min_length=1,max_length=255)
    text:str=Field(max_length=1048576)
class Edit(BaseModel):
    text:str=Field(max_length=1048576)
    expected_revision:int=Field(ge=0)
class Target(BaseModel):
    group_id:str
class Upload(BaseModel):
    library_id:str
    group_id:str
    name:str=Field(min_length=1,max_length=255)
    size:int=Field(ge=0)
    sha256:str
    part_size:int=Field(default=1048576,ge=1,le=16777216)
def create_app(sec,repo,transfer,actor_scope=None):
    app=FastAPI(title="EVA Authorized Lab",version="0.0.8")
    def raw(req):
        a=req.headers.get("authorization","")
        return a[7:] if a.startswith("Bearer ") else ""
    def execute(req,action,target,fn):
        user=None
        # Serializes all authenticated operations AND trusted grant changes
        # within this Security instance; does not protect multiple processes.
        with sec.lock:
            try:
                user=sec.authenticate(raw(req))
                if actor_scope:
                    with actor_scope(user):result=fn(user)
                else:result=fn(user)
            except Unauthorized:
                sec.record(user,action,target,"unauthorized")
                raise HTTPException(401,"authentication required",headers={"WWW-Authenticate":"Bearer"})
            except (Denied,KeyError,NoResultFound):
                sec.record(user,action,target,"denied")
                raise HTTPException(404,"resource not found")
            except (Conflict,IntegrityError):
                sec.record(user,action,target,"conflict")
                raise HTTPException(409,"state conflict")
            except ValueError:
                sec.record(user,action,target,"invalid")
                raise HTTPException(400,"invalid request")
            except OSError:
                sec.record(user,action,target,"error")
                raise HTTPException(503,"storage unavailable")
            sec.record(user,action,target,"ok")
            return result
    @app.post("/auth/login")
    def login(x:Login):
        try: t=sec.login(x.username,x.password)
        except Unauthorized:
            sec.record(None,"login","","denied")
            raise HTTPException(401,"invalid credentials")
        sec.record(None,"login","","ok")
        return JSONResponse({"access_token":t,"token_type":"bearer","expires_in":sec.ttl},headers={"Cache-Control":"no-store"})
    @app.post("/auth/logout")
    def logout(req:Request):
        return execute(req,"logout","",lambda u: (sec.logout(raw(req)) or {"ok":True}))
    @app.get("/libraries")
    def list_libraries(req:Request):
        def op(u):
            with repo.engine.connect() as c:
                return [dict(r) for r in c.execute(select(libraries.c.id,libraries.c.name,grants.c.role).join(grants,grants.c.library_id==libraries.c.id).where(grants.c.user_id==u)).mappings()]
        return execute(req,"list_libraries","",op)
    @app.get("/libraries/{lib}/groups")
    def list_groups(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with repo.engine.connect() as c: return [dict(r) for r in c.execute(select(groups).where(groups.c.library_id==lib)).mappings()]
        return execute(req,"list_groups",lib,op)
    @app.get("/groups/{g}/documents")
    def list_documents(g:str,req:Request):
        def op(u):
            sec.group(u,g)
            return [repo.info(k) for k in repo.list_group(g)]
        return execute(req,"list_documents",g,op)
    @app.post("/documents",status_code=201)
    def create(x:Create,req:Request):
        def op(u):
            sec.require(u,x.library_id,True)
            if sec.group(u,x.group_id,True)!=x.library_id: raise Denied()
            return {"id":repo.create(x.library_id,x.group_id,x.name,x.text.encode())}
        return execute(req,"create",x.group_id,op)
    @app.get("/documents/{k}")
    def read(k:str,req:Request):
        def op(u):
            sec.document(u,k)
            with repo.engine.connect() as c:
                d=repo._doc(c,k)
                size=c.execute(select(blobs.c.size_bytes).join(versions,versions.c.sha256==blobs.c.sha256).where(versions.c.document_id==k,versions.c.number==d["revision"])).scalar_one()
            if size>1048576: raise ValueError("text preview size limit")
            return {"document":repo.info(k),"text":repo.read(k).decode("utf-8",errors="replace")}
        return execute(req,"read",k,op)
    @app.put("/documents/{k}/content")
    def edit(k:str,x:Edit,req:Request):
        def op(u):
            sec.document(u,k,True); return {"revision":repo.edit(k,x.text.encode(),x.expected_revision)}
        return execute(req,"edit",k,op)
    @app.post("/documents/{k}/replicate")
    def replicate(k:str,x:Target,req:Request):
        def op(u):
            if sec.document(u,k,True)!=sec.group(u,x.group_id,True): raise Denied()
            repo.replicate(k,x.group_id); return {"ok":True}
        return execute(req,"replicate",k,op)
    @app.post("/documents/{k}/duplicate",status_code=201)
    def duplicate(k:str,x:Target,req:Request):
        def op(u):
            sec.document(u,k); sec.group(u,x.group_id,True)
            return {"id":repo.duplicate(k,x.group_id)}
        return execute(req,"duplicate",k,op)
    @app.delete("/documents/{k}/placements/{g}")
    def remove(k:str,g:str,req:Request):
        def op(u):
            if sec.document(u,k,True)!=sec.group(u,g,True): raise Denied()
            repo.remove(k,g); return {"ok":True}
        return execute(req,"remove",k,op)
    @app.post("/documents/{k}/restore")
    def restore(k:str,x:Target,req:Request):
        def op(u):
            if sec.document(u,k,True)!=sec.group(u,x.group_id,True): raise Denied()
            repo.restore(k,x.group_id); return {"ok":True}
        return execute(req,"restore",k,op)
    @app.post("/uploads",status_code=201)
    def start(x:Upload,req:Request):
        def op(u):
            sec.require(u,x.library_id,True)
            if sec.group(u,x.group_id,True)!=x.library_id: raise Denied()
            return {"id":transfer.start(u,x.library_id,x.group_id,x.name,x.size,x.sha256,x.part_size)}
        return execute(req,"upload_start",x.group_id,op)
    @app.get("/uploads/{sid}")
    def status(sid:str,req:Request):
        def op(u): sec.upload(u,sid); return transfer.status(u,sid)
        return execute(req,"upload_status",sid,op)
    @app.put("/uploads/{sid}/parts/{number}")
    async def part(sid:str,number:int,req:Request):
        def limit(u): sec.upload(u,sid,True); return transfer.status(u,sid)["part_size"]
        cap=execute(req,"upload_part_check",sid,limit)
        data=bytearray()
        async for chunk in req.stream():
            if len(data)+len(chunk)>cap: raise HTTPException(413,"part too large")
            data.extend(chunk)
        def op(u):
            sec.upload(u,sid,True)
            transfer.put_part(u,sid,number,bytes(data),req.headers.get("x-content-sha256",""))
            return {"ok":True}
        from starlette.concurrency import run_in_threadpool
        return await run_in_threadpool(execute,req,"upload_part",sid,op)
    @app.post("/uploads/{sid}/complete")
    def complete(sid:str,req:Request):
        def op(u): sec.upload(u,sid,True); return {"document_id":transfer.complete(u,sid)}
        return execute(req,"upload_complete",sid,op)
    @app.delete("/uploads/{sid}")
    def abort(sid:str,req:Request):
        def op(u): sec.upload(u,sid,True); transfer.abort(u,sid); return {"ok":True}
        return execute(req,"upload_abort",sid,op)
    @app.get("/documents/{k}/content")
    def binary(k:str,req:Request):
        def op(u):
            sec.document(u,k)
            with repo.engine.connect() as c:
                d=repo._doc(c,k)
                key=c.execute(select(versions.c.sha256).where(versions.c.document_id==k,versions.c.number==d["revision"])).scalar_one()
                size=c.execute(select(blobs.c.size_bytes).where(blobs.c.sha256==key)).scalar_one()
            # Bounded test-only read; production must stream via coordinated leases.
            if size>32*1024*1024: raise ValueError("lab size limit")
            data=repo.storage.get(key)
            if len(data)!=size: raise IOError("size mismatch")
            headers={"Accept-Ranges":"bytes","ETag":'"'+key+'"',"Cache-Control":"no-store"}
            rh=req.headers.get("range")
            if req.headers.get("if-range") not in (None,headers["ETag"]): rh=None
            try: start,end,code=byte_range(rh,size)
            except Unsatisfiable: return Response(status_code=416,headers={**headers,"Content-Range":f"bytes */{size}"})
            if code==206: headers["Content-Range"]=f"bytes {start}-{end-1}/{size}"
            return Response(data[start:end],status_code=code,headers=headers,media_type="application/octet-stream")
        return execute(req,"download",k,op)
    from fastapi.openapi.utils import get_openapi
    def contract():
        if app.openapi_schema: return app.openapi_schema
        spec=get_openapi(title=app.title,version=app.version,routes=app.routes)
        spec.setdefault("components",{}).setdefault("securitySchemes",{})["BearerAuth"]={"type":"http","scheme":"bearer"}
        for path,operations in spec["paths"].items():
            if path!="/auth/login":
                for operation in operations.values(): operation["security"]=[{"BearerAuth":[]}]
        app.openapi_schema=spec
        return spec
    app.openapi=contract
    return app
