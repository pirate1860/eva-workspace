"""Read-only bounded document preview, independent of browser HTML execution."""
import re
from sqlalchemy import select
from schema import versions,blobs
from processing import extract,MAX_BYTES
from fastapi import Request,HTTPException,Query
from pathlib import Path
def markdown_blocks(text):
    blocks=[];code=[];fence=None
    for line in text.splitlines():
        m=re.match(r"^\s{0,3}(`{3,}|~{3,})(.*)$",line)
        if fence:
            if m and m[1][0]==fence[0] and len(m[1])>=len(fence) and not m[2].strip():
                blocks.append({"kind":"code","text":"\n".join(code)});code=[];fence=None
            else:code.append(line)
        elif m:fence=m[1]
        else:
            h=re.match(r"^\s{0,3}(#{1,6})\s+(.*)$",line)
            b=re.match(r"^\s*[-*+]\s+(.*)$",line)
            if h:blocks.append({"kind":"heading","level":len(h[1]),"text":h[2]})
            elif b:blocks.append({"kind":"bullet","text":b[1]})
            elif line.strip():blocks.append({"kind":"paragraph","text":line})
        if len(blocks)>=2000:break
    if fence and len(blocks)<2000:blocks.append({"kind":"code","text":"\n".join(code)})
    return blocks
def install(app,db,repo,sec,auth):
    @app.get("/system/documents/{key}/preview")
    def preview(key:str,req:Request,revision:int=Query(ge=0)):
        def op(u):
            sec.document(u,key)
            with db.connect() as c:
                d=repo._doc(c,key)
                if d["revision"]!=revision:raise HTTPException(409,"revision changed")
                sha,size=c.execute(select(versions.c.sha256,blobs.c.size_bytes).join(blobs,blobs.c.sha256==versions.c.sha256).where(versions.c.document_id==key,versions.c.number==revision)).one()
            if size>MAX_BYTES:raise HTTPException(413,"preview input limit")
            mime,state,text=extract(repo.storage.get(sha),d["name"])
            truncated=len(text)>100000 or state=="TRUNCATED"
            text=text[:100000]
            blocks=markdown_blocks(text) if mime=="text/markdown" else [{"kind":"plain","text":text}]
            return {"revision":revision,"mime":mime,"state":state,"blocks":blocks,"truncated":truncated or len(blocks)>=2000,"layout":"structured-text"}
        return auth(req,"reader_preview",key,op)
