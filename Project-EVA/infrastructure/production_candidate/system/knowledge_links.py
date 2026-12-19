"""Bounded current-body link discovery and exact current-original duplicates."""
import re
from sqlalchemy import select,and_
from schema import docs,versions,blobs
from fastapi import Request,HTTPException
from uuid import UUID
TOKEN=re.compile(r"(?<![A-Za-z0-9_])eva://document/([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})(?![A-Za-z0-9_-])")
def targets(text):
    return {str(UUID(m.group(1))) for m in TOKEN.finditer(text)}
def discover(db,sec,u,key,source):
    lib=sec.document(u,key)
    with db.connect() as c:
        rows=list(c.execute(select(docs.c.id,docs.c.name,docs.c.revision).where(docs.c.library_id==lib,docs.c.trashed==False).order_by(docs.c.id).limit(1001)).mappings())
        if len(rows)>1000:raise HTTPException(409,"link corpus limit")
        lookup={r["id"]:dict(r) for r in rows}
        if key not in lookup:raise KeyError(key)
        outgoing=[];incoming=[];missing=0;budget=0;unresolved=0;ready=False
        for r in rows:
            hit=source(c,r["id"])
            if not hit or hit["state"] not in ("READY","EMPTY"):
                missing+=1;continue
            text=hit["text"];budget+=len(text)
            if budget>20_000_000:raise HTTPException(409,"link text budget")
            ids=targets(text)
            if r["id"]==key:
                ready=True
                outgoing=[lookup[k] for k in sorted(ids) if k in lookup and k!=key]
                # Never disclose whether an unresolved UUID exists in another library.
                unresolved=len(ids-set(lookup))
            elif key in ids:incoming.append(dict(r))
        return {"uri":"eva://document/"+key,"source_ready":ready,"outgoing":outgoing,"incoming":incoming,"unresolved_count":unresolved,"body_unavailable":missing}
def duplicates(db,sec,u,lib):
    sec.require(u,lib)
    with db.connect() as c:
        q=select(docs.c.id,docs.c.name,docs.c.revision,versions.c.sha256,blobs.c.size_bytes).join(versions,and_(versions.c.document_id==docs.c.id,versions.c.number==docs.c.revision)).join(blobs,blobs.c.sha256==versions.c.sha256).where(docs.c.library_id==lib,docs.c.trashed==False).order_by(docs.c.id).limit(1001)
        rows=list(c.execute(q).mappings())
        if len(rows)>1000:raise HTTPException(409,"duplicate corpus limit")
        by={}
        for r in rows:
            by.setdefault(r["sha256"],[]).append({k:r[k] for k in ("id","name","revision","size_bytes")})
        groups=[{"sha256":sha,"documents":items,"count":len(items)} for sha,items in sorted(by.items()) if len(items)>1]
        return {"groups":groups,"examined":len(rows),"mode":"current-sha256"}
def install(app,db,sec,auth,source):
    @app.get("/system/documents/{key}/links")
    def links(key:str,req:Request):
        return auth(req,"document_links",key,lambda u:discover(db,sec,u,key,source))
    @app.get("/system/libraries/{lib}/duplicates")
    def duplicate_list(lib:str,req:Request):
        return auth(req,"exact_duplicates",lib,lambda u:duplicates(db,sec,u,lib))
