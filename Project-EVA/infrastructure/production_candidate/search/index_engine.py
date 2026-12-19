"""Persistent normalized body projection and exact substring candidate index.
Trusted internal candidate, not wired into the Core HTTP service.
"""
import hashlib,json
from sqlalchemy import (MetaData,Table,Column,String,Integer,Text,ForeignKey,Index,
    select,insert,delete,and_,func)
from bootstrap import metadata as core_metadata
from schema import docs,versions
from processing import cache,PARSER_VERSION
from organization import tags,properties
from search_engine import norm,parse,evaluate,snippet,search_body
from jobs.job_queue import Queue
from fastapi import HTTPException
metadata=MetaData()
VERSION="char12-v2"
projection=Table("search_projection",metadata,
    Column("document_id",String(36),primary_key=True),
    Column("revision",Integer,nullable=False),
    Column("source_name",String(255),nullable=False),
    Column("sha256",String(64),nullable=False),
    Column("parser_version",String(16),nullable=False),
    Column("index_version",String(32),nullable=False),
    Column("fingerprint",String(64),nullable=False),
    Column("text",Text,nullable=False))
postings=Table("search_postings",metadata,
    Column("document_id",String(36),ForeignKey("search_projection.document_id",ondelete="CASCADE"),primary_key=True),
    Column("gram",String(2),primary_key=True))
Index("ix_search_gram",postings.c.gram,postings.c.document_id)
def grams(s):
    return set(s)|{s[i:i+2] for i in range(len(s)-1)}
def fingerprint(row):
    return hashlib.sha256(json.dumps(dict(row),sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def current(c,key,lock=False,version=PARSER_VERSION):
    q=select(docs).where(docs.c.id==key,docs.c.trashed==False)
    if lock and c.dialect.name=="postgresql":q=q.with_for_update()
    d=c.execute(q).mappings().one_or_none()
    if not d:return None
    q=select(cache).join(versions,and_(versions.c.document_id==cache.c.document_id,versions.c.number==cache.c.revision,versions.c.sha256==cache.c.sha256)).where(cache.c.document_id==key,cache.c.revision==d["revision"],cache.c.source_name==d["name"],cache.c.parser_version==version,cache.c.state.in_(["READY","EMPTY"]))
    if lock and c.dialect.name=="postgresql":q=q.with_for_update(of=cache)
    r=c.execute(q).mappings().one_or_none()
    return dict(r) if r else None
def enqueue_index(queue,key,source=current):
    with queue.engine.connect() as c:r=source(c,key)
    if r is None:return None
    fp=fingerprint(r)
    return queue.enqueue("index:"+key+":"+fp[:64],"index_body",{"document_id":key,"fingerprint":fp})
def handler(engine,source=current):
    def build(payload):
        key=payload["document_id"];fp=payload["fingerprint"]
        with engine.connect() as c:r=source(c,key)
        if r is None or fingerprint(r)!=fp:return {"outcome":"stale"},None
        text=norm(search_body(r))
        if len(text)>1_000_000:raise ValueError("normalized text budget")
        gs=grams(text)
        if len(gs)>200000:raise ValueError("posting budget")
        def effect(c,job):
            latest=source(c,key,True)
            if latest is None or fingerprint(latest)!=fp:
                # Roll back the completion and retry. Never overwrite newer projection.
                raise RuntimeError("source changed before commit")
            c.execute(delete(postings).where(postings.c.document_id==key))
            c.execute(delete(projection).where(projection.c.document_id==key))
            c.execute(insert(projection).values(document_id=key,revision=r["revision"],source_name=r["source_name"],sha256=r["sha256"],parser_version=r["parser_version"],index_version=VERSION,fingerprint=fp,text=text))
            ordered=sorted(gs)
            for i in range(0,len(ordered),1000):
                c.execute(insert(postings),[{"document_id":key,"gram":g} for g in ordered[i:i+1000]])
        return {"outcome":"indexed","grams":len(gs)},effect
    return build
def integrity(c,key,source=current):
    r=source(c,key)
    pr=c.execute(select(projection).where(projection.c.document_id==key)).mappings().one_or_none()
    actual=set(c.execute(select(postings.c.gram).where(postings.c.document_id==key)).scalars())
    if not r:return {"state":"UNAVAILABLE","postings":len(actual)}
    if not pr:return {"state":"MISSING","postings":len(actual)}
    if pr["fingerprint"]!=fingerprint(r) or pr["index_version"]!=VERSION:return {"state":"STALE","postings":len(actual)}
    text=norm(search_body(r))
    expected=grams(text)
    if pr["text"]!=text or actual!=expected:return {"state":"CORRUPT","postings":len(actual),"expected":len(expected)}
    return {"state":"VALID","postings":len(actual)}
def leaves(ast):
    if ast[0]=="term":return {ast[2]} if ast[1] in ("any","body") else set()
    return set().union(*(leaves(a) for a in ast[1:]))
def candidate_ids(c,term,library_id):
    # All selected grams must occur. Exact check is still mandatory.
    gs=sorted(grams(term))[:64]
    q=select(postings.c.document_id).join(docs,docs.c.id==postings.c.document_id).where(docs.c.library_id==library_id,docs.c.trashed==False,postings.c.gram.in_(gs)).group_by(postings.c.document_id).having(func.count()==len(gs))
    return set(c.execute(q).scalars())
def search(db,sec,u,library_id,ast,limit=50,offset=0,source=current):
    if not 1<=limit<=100 or not 0<=offset<=1000:raise ValueError("page limit")
    # Same single-instance authorization boundary as Core. No cross-process claim.
    with sec.lock:
        sec.require(u,library_id)
        with db.connect() as c:
            rows=list(c.execute(select(docs.c.id,docs.c.name,docs.c.revision).where(docs.c.library_id==library_id,docs.c.trashed==False).order_by(docs.c.id).limit(1001)).mappings())
            if len(rows)>1000:raise HTTPException(409,"reference document budget")
            candidates={t:candidate_ids(c,t,library_id) for t in leaves(ast)}
            out=[];missing=0;indexed=0;fallback=0;characters=0
            for d in rows:
                key=d["id"];r=source(c,key);body=r["text"] if r else None
                pr=c.execute(select(projection).where(projection.c.document_id==key)).mappings().one_or_none()
                valid=bool(r and pr and integrity(c,key,source)["state"]=="VALID")
                if body is None:missing+=1
                else:
                    characters+=len(body)
                    if characters>20_000_000:raise HTTPException(409,"reference text budget")
                    if valid:indexed+=1
                    else:fallback+=1
                ts=list(c.execute(select(tags.c.tag).where(tags.c.document_id==key)).scalars())
                comment=c.execute(select(properties.c.comment).where(properties.c.document_id==key)).scalar_one_or_none() or ""
                fields={"name":[d["name"]],"tag":ts,"comment":[comment],"body":None if body is None else [search_body(r)]}
                # Evaluate body leaves with exact substring after candidate filtering;
                # reuse original evaluator for all logical operations.
                def ev(a):
                    op=a[0]
                    if op=="term":
                        if not valid or a[1] not in ("any","body"):return evaluate(a,fields)
                        b=key in candidates[a[2]] and a[2] in pr["text"]
                        if a[1]=="body":return b,int(b)
                        hit,score=evaluate(a,{**fields,"body":[]})
                        return bool(hit or b),score+int(b)
                    x,sx=ev(a[1])
                    if op=="not":return (None if x is None else not x,0)
                    y,sy=ev(a[2])
                    if op=="and":return (False,0) if False in (x,y) else (None,0) if None in (x,y) else (True,sx+sy)
                    return (True,(sx if x else 0)+(sy if y else 0)) if True in (x,y) else (None,0) if None in (x,y) else (False,0)
                yes,score=ev(ast)
                if yes is True:out.append({**dict(d),"score":score,"snippet":snippet(body,ast)})
            out.sort(key=lambda d:(-d["score"],norm(d["name"]),d["id"]))
            return {"results":out[offset:offset+limit],"total":len(out),"examined":len(rows),"body_unavailable":missing,"indexed":indexed,"fallback":fallback,"mode":"persistent-gram-reference"}
