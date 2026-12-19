"""In-process test interface only. Fixed test principal is NOT authentication."""
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from repository import Conflict
from schema import versions, blobs
from storage import keypath
from ranges import byte_range, read_range, Unsatisfiable
class Start(BaseModel):
    library_id:str
    group_id:str
    name:str
    size:int=Field(ge=0)
    sha256:str
    part_size:int=Field(default=1048576,ge=1,le=16777216)
def create_app(transfer,principal):
    app=FastAPI(title="EVA Transfer Lab",version="0.0.6")
    def call(fn,*args):
        try: return fn(principal,*args)
        except KeyError: raise HTTPException(404,"session not found")
        except Conflict: raise HTTPException(409,"state conflict")
        except ValueError: raise HTTPException(400,"invalid data")
        except OSError: raise HTTPException(503,"storage unavailable")
    @app.post("/uploads",status_code=201)
    def start(x:Start):
        return {"id":call(transfer.start,x.library_id,x.group_id,x.name,x.size,x.sha256,x.part_size)}
    @app.get("/uploads/{sid}")
    def status(sid:str): return call(transfer.status,sid)
    @app.put("/uploads/{sid}/parts/{number}")
    async def part(sid:str,number:int,request:Request):
        s=call(transfer.status,sid)
        limit=s["part_size"]
        data=bytearray()
        async for chunk in request.stream():
            if len(data)+len(chunk)>limit: raise HTTPException(413,"part too large")
            data.extend(chunk)
        call(transfer.put_part,sid,number,bytes(data),request.headers.get("x-content-sha256",""))
        return {"ok":True}
    @app.post("/uploads/{sid}/complete")
    def complete(sid:str): return {"document_id":call(transfer.complete,sid)}
    @app.delete("/uploads/{sid}")
    def abort(sid:str):
        call(transfer.abort,sid); return {"ok":True}
    # Document access is intentionally not exposed: read only completed uploads
    # owned by the fixed test principal, with no production authentication claim.
    @app.get("/uploads/{sid}/content")
    def content(sid:str,request:Request):
        s=call(transfer.status,sid)
        if s["state"]!="COMMITTED": raise HTTPException(409,"not committed")
        with transfer.engine.connect() as c:
            try: d=transfer.repo._doc(c,s["document_id"])
            except KeyError: raise HTTPException(404,"document not available")
            # Read the original immutable upload, not current mutable document version.
            key=c.execute(select(versions.c.sha256).where(versions.c.document_id==d["id"],versions.c.number==0)).scalar_one()
            size=c.execute(select(blobs.c.size_bytes).where(blobs.c.sha256==key)).scalar_one()
        path=transfer.repo.storage.root/keypath(key)
        if not path.is_file() or path.stat().st_size!=size: raise HTTPException(503,"storage unavailable")
        headers={"Accept-Ranges":"bytes","ETag":'"'+key+'"'}
        # If-Range only recognizes the exact strong ETag; otherwise send full body.
        rh=request.headers.get("range")
        ir=request.headers.get("if-range")
        if ir is not None and ir!=headers["ETag"]: rh=None
        try: start,end,code=byte_range(rh,size)
        except Unsatisfiable:
            return Response(status_code=416,headers={**headers,"Content-Range":f"bytes */{size}"})
        headers["Content-Length"]=str(end-start)
        if code==206: headers["Content-Range"]=f"bytes {start}-{end-1}/{size}"
        return StreamingResponse(read_range(path,start,end),status_code=code,headers=headers,media_type="application/octet-stream")
    return app
