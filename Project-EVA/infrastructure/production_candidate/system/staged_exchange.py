"""Single-process staged batch commit; synchronous and explicitly user-approved."""
import hashlib,json
from sqlalchemy import select,insert,update
from pydantic import BaseModel,Field
from fastapi import Request,HTTPException
from bulk_exchange import component
from engine import sessions,parts
from schema import groups
from organization import parents
from repository import uid,Conflict
from security import Denied
from jobs.job_queue import jobs,encoded
MAX_TOTAL=128*1024*1024
class File(BaseModel):
    session_id:str=Field(min_length=36,max_length=36)
    path:list[str]=Field(min_length=1,max_length=16)
class Commit(BaseModel):
    group_id:str
    request_id:str=Field(pattern="^[a-f0-9]{32}$")
    files:list[File]=Field(min_length=1,max_length=100)
def commit(db,repo,transfer,sec,q,u,lib,x):
    sec.require(u,lib,True)
    if sec.group(u,x.group_id,True)!=lib:raise Denied()
    entries=[];seen=set();prefixes={};session_ids=set()
    for f in x.files:
        path=tuple(component(k) for k in f.path);folded=tuple(k.casefold() for k in path)
        if folded in seen or f.session_id in session_ids:raise ValueError("duplicate file or session")
        seen.add(folded);session_ids.add(f.session_id)
        for i in range(1,len(path)):
            if prefixes.setdefault(folded[:i],path[:i])!=path[:i]:raise ValueError("ambiguous directory")
        entries.append((path,f.session_id))
    if any(k[:i] in seen for k in seen for i in range(1,len(k))):raise ValueError("file directory collision")
    payload=encoded({"actor":u,"library":lib,"group":x.group_id,"files":sorted(entries)})
    dedup="batch-receipt:"+hashlib.sha256((u+":"+x.request_id).encode()).hexdigest()
    with transfer.lock,q.tx() as c:
        old=c.execute(select(jobs).where(jobs.c.dedup_key==dedup)).mappings().one_or_none()
        if old:
            if old["kind"]!="batch_commit_receipt" or old["payload"]!=payload or old["state"]!="SUCCEEDED":raise Conflict("request reused")
            return json.loads(old["result"])
        prepared=[];total=0
        for path,sid in sorted(entries):
            s=transfer._session(c,u,sid)
            if s["library_id"]!=lib or s["group_id"]!=x.group_id:raise Denied()
            if s["state"]!="OPEN" or s["name"]!=path[-1]:raise Conflict("session not available")
            total+=s["size"]
            if total>MAX_TOTAL or s["size"]>32*1024*1024:raise ValueError("batch capacity")
            prepared.append((path,sid,s))
        folders={():x.group_id};out=[]
        for path,sid,s in prepared:
            rows=list(c.execute(select(parts).where(parts.c.session_id==sid).order_by(parts.c.number)).mappings())
            count=(s["size"]+s["part_size"]-1)//s["part_size"]
            if [r["number"] for r in rows]!=list(range(count)):raise Conflict("missing parts")
            data=bytearray()
            for row in rows:
                expected=min(s["part_size"],s["size"]-row["number"]*s["part_size"])
                if row["size"]!=expected:raise IOError("invalid part size")
                with transfer._path(sid,row["number"]).open("rb") as f:piece=f.read(expected+1)
                if len(piece)!=expected or hashlib.sha256(piece).hexdigest()!=row["sha256"]:raise IOError("part integrity")
                data.extend(piece)
            if len(data)!=s["size"] or hashlib.sha256(data).hexdigest()!=s["expected_hash"]:raise ValueError("file integrity")
            sha=repo.storage.put(bytes(data))
            if sha!=s["expected_hash"]:raise IOError("storage digest mismatch")
            for i in range(1,len(path)):
                prefix=path[:i]
                if prefix not in folders:
                    g=uid();c.execute(insert(groups).values(id=g,library_id=lib,name=prefix[-1]))
                    c.execute(insert(parents).values(group_id=g,parent_id=folders[prefix[:-1]],library_id=lib));folders[prefix]=g
            k=repo._create(c,lib,folders[path[:-1]],path[-1],sha,len(data))
            c.execute(update(sessions).where(sessions.c.id==sid).values(state="COMMITTED",document_id=k))
            out.append({"path":list(path),"document_id":k,"sha256":sha})
        result={"documents":out,"created_groups":len(folders)-1,"bytes":total}
        now=q.now(c);row=dict(id=uid(),dedup_key=dedup,kind="batch_commit_receipt",payload=payload,state="SUCCEEDED",priority=0,initial_delay=0,available_at=now,attempt=1,max_attempts=1,result=encoded(result))
        c.execute(insert(jobs).values(**row));q.event(c,row,"SUCCEEDED","batch_committed",now)
        return result
def install(app,db,repo,transfer,sec,q,auth):
    @app.post("/system/libraries/{lib}/staged-import")
    def staged(lib:str,x:Commit,req:Request):
        try:return auth(req,"staged_import",lib,lambda u:commit(db,repo,transfer,sec,q,u,lib,x))
        except OSError:raise HTTPException(503,"staged content unavailable or corrupt")
