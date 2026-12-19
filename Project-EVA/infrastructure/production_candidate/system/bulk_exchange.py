"""Bounded original-file exchange, not a full database backup."""
import base64,binascii,hashlib,io,json,unicodedata,zipfile
from sqlalchemy import select,insert,and_
from schema import groups,docs,placements,versions,blobs
from organization import parents,tags,properties
from repository import uid
from security import Denied
from pydantic import BaseModel,Field
from fastapi import Request,Response,HTTPException
MAX_TOTAL=2*1024*1024
MAX_EXPORT=32*1024*1024
def component(s):
    s=unicodedata.normalize("NFC",s)
    if not s or s in (".","..") or len(s)>255 or any(ord(x)<32 or x in '/\\:' for x in s) or s.endswith((" ",".")):
        raise ValueError("invalid path component")
    return s
class Entry(BaseModel):
    path:list[str]=Field(min_length=1,max_length=16)
    data_base64:str=Field(max_length=MAX_TOTAL*2)
    sha256:str=Field(pattern="^[a-f0-9]{64}$")
class Batch(BaseModel):
    group_id:str
    files:list[Entry]=Field(min_length=1,max_length=100)
def ingest(db,repo,sec,u,lib,batch):
    sec.require(u,lib,True)
    if sec.group(u,batch.group_id,True)!=lib:raise Denied()
    entries=[];seen=set();prefixes={};total=0
    for f in batch.files:
        path=tuple(component(x) for x in f.path)
        folded=tuple(x.casefold() for x in path)
        if folded in seen:raise ValueError("duplicate path")
        seen.add(folded)
        for i in range(1,len(path)):
            old=prefixes.setdefault(folded[:i],path[:i])
            if old!=path[:i]:raise ValueError("ambiguous folder casing")
        try:data=base64.b64decode(f.data_base64,validate=True)
        except (ValueError,binascii.Error):raise ValueError("invalid base64")
        total+=len(data)
        if total>MAX_TOTAL or hashlib.sha256(data).hexdigest()!=f.sha256:raise ValueError("size or checksum mismatch")
        entries.append((path,data))
    if any(x[:i] in seen for x in seen for i in range(1,len(x))):raise ValueError("file directory collision")
    # Validate all input before touching storage. Physical orphan objects on later failure are possible.
    prepared=[(path,repo.storage.put(data),len(data)) for path,data in entries]
    folders={():batch.group_id};out=[]
    with db.begin() as c:
        for path,key,size in sorted(prepared):
            for i in range(1,len(path)):
                prefix=path[:i]
                if prefix not in folders:
                    g=uid();c.execute(insert(groups).values(id=g,library_id=lib,name=prefix[-1]))
                    c.execute(insert(parents).values(group_id=g,parent_id=folders[prefix[:-1]],library_id=lib));folders[prefix]=g
            k=repo._create(c,lib,folders[path[:-1]],path[-1],key,size)
            out.append({"path":list(path),"document_id":k,"sha256":key})
    return {"documents":out,"created_groups":len(folders)-1,"bytes":total}
def safe_name(s):
    s="".join(x if x.isalnum() or x in " ._-" else "_" for x in s).strip(" .")
    return s[:80] or "item"
def export(db,repo,sec,u,lib,buffer=None,max_export=MAX_EXPORT):
    sec.require(u,lib)
    with db.connect() as c:
        gs=list(c.execute(select(groups.c.id,groups.c.name,parents.c.parent_id).outerjoin(parents,groups.c.id==parents.c.group_id).where(groups.c.library_id==lib).limit(501)).mappings())
        if len(gs)>500:raise ValueError("group limit")
        lookup={r["id"]:r for r in gs}
        def route(k):
            seen=set();parts=[]
            while k is not None:
                if k in seen or k not in lookup or len(parts)>=16:raise ValueError("invalid group tree")
                seen.add(k);r=lookup[k];parts.append(safe_name(r["name"])+"--"+k);k=r["parent_id"]
            return "/".join(reversed(parts))
        q=select(docs.c.id,docs.c.name,docs.c.revision,placements.c.group_id,versions.c.sha256,blobs.c.size_bytes).join(placements,placements.c.document_id==docs.c.id).join(versions,and_(versions.c.document_id==docs.c.id,versions.c.number==docs.c.revision)).join(blobs,blobs.c.sha256==versions.c.sha256).where(docs.c.library_id==lib,docs.c.trashed==False).order_by(docs.c.id,placements.c.group_id).limit(1001)
        rows=list(c.execute(q).mappings())
        if len(rows)>1000 or sum(r["size_bytes"] for r in rows)>max_export:raise ValueError("export limit")
        manifest={"format":"eva-original-export-v1","library_id":lib,"groups":[dict(r) for r in gs],"placements":[],"limitations":["current originals only","not a restorable database backup"]}
        buf=io.BytesIO() if buffer is None else buffer
        with zipfile.ZipFile(buf,"w",zipfile.ZIP_STORED) as z:
            for g in sorted(lookup):z.writestr("files/"+route(g)+"/",b"")
            for r in rows:
                data=repo.storage.get(r["sha256"])
                if len(data)!=r["size_bytes"] or hashlib.sha256(data).hexdigest()!=r["sha256"]:raise IOError("original mismatch")
                name="files/"+route(r["group_id"])+"/"+r["id"]+"--"+safe_name(r["name"])
                z.writestr(name,data)
                manifest["placements"].append({**dict(r),"archive_path":name})
            z.writestr("MANIFEST.json",json.dumps(manifest,ensure_ascii=False,indent=2))
    if buffer is None:return buf.getvalue()
    buf.seek(0);return buf
def install(app,db,repo,sec,auth):
    @app.post("/system/libraries/{lib}/batch-import",status_code=201)
    def batch_import(lib:str,x:Batch,req:Request):
        return auth(req,"batch_import",lib,lambda u:ingest(db,repo,sec,u,lib,x))
    @app.get("/system/libraries/{lib}/original-export")
    def original_export(lib:str,req:Request):
        data=auth(req,"original_export",lib,lambda u:export(db,repo,sec,u,lib))
        return Response(data,media_type="application/zip",headers={"Content-Disposition":"attachment; filename=eva-originals.zip"})

    @app.get("/system/libraries/{lib}/stream-export")
    def stream_export(lib:str,req:Request):
        import tempfile
        from fastapi.responses import StreamingResponse
        from starlette.background import BackgroundTask
        buf=tempfile.SpooledTemporaryFile(max_size=4*1024*1024,mode="w+b")
        try:auth(req,"stream_export",lib,lambda u:export(db,repo,sec,u,lib,buf,128*1024*1024))
        except BaseException:buf.close();raise
        def chunks():
            try:
                while True:
                    chunk=buf.read(1024*1024)
                    if not chunk:break
                    yield chunk
            finally:buf.close()
        return StreamingResponse(chunks(),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=eva-originals.zip"},background=BackgroundTask(buf.close))
