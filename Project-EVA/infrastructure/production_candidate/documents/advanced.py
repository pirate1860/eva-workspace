"""Internal advanced document operations; single-instance security boundary."""
import json,hashlib,math
from datetime import date
from sqlalchemy import MetaData,Table,Column,String,Integer,Text,ForeignKey,UniqueConstraint,select,insert,update,delete
from bootstrap import metadata as core_metadata
from schema import docs,versions
from repository import Conflict,uid
from jobs.job_queue import Queue
metadata=MetaData()
fields=Table("custom_fields",metadata,Column("id",String(36),primary_key=True),Column("library_id",String(36),nullable=False),Column("name",String(128),nullable=False),Column("kind",String(16),nullable=False),UniqueConstraint("library_id","name"))
values=Table("custom_values",metadata,Column("document_id",String(36),primary_key=True),Column("field_id",String(36),ForeignKey("custom_fields.id"),primary_key=True),Column("value",Text),Column("generation",Integer,nullable=False))
labels=Table("named_versions",metadata,Column("document_id",String(36),primary_key=True),Column("revision",Integer,primary_key=True),Column("name",String(128),nullable=False),Column("note",Text,nullable=False))
def encode(kind,v):
    if kind=="text":ok=isinstance(v,str) and len(v)<=4096 and chr(0) not in v
    elif kind=="number":ok=type(v) in (int,float) and abs(v)<=10**15 and math.isfinite(v)
    elif kind=="boolean":ok=type(v) is bool
    elif kind=="date":
        try:ok=isinstance(v,str) and date.fromisoformat(v).isoformat()==v
        except ValueError:ok=False
    else:ok=False
    if not ok:raise ValueError("invalid field value")
    return json.dumps(v,ensure_ascii=False,allow_nan=False)
class Advanced:
    def __init__(self,db,repo,sec):self.db=db;self.repo=repo;self.sec=sec;self.tx=Queue(db).tx
    def define(self,u,lib,name,kind):
        name=name.strip()
        if not 1<=len(name)<=128 or kind not in ("text","number","boolean","date"):raise ValueError("invalid field")
        with self.sec.lock:
            self.sec.require(u,lib,True)
            with self.tx() as c:
                k=uid();c.execute(insert(fields).values(id=k,library_id=lib,name=name,kind=kind));return k
    def _field(self,c,k):
        return c.execute(select(fields).where(fields.c.id==k)).mappings().one()
    def _snapshot(self,c,u,field,keys,write=True):
        f=self._field(c,field);self.sec.require(u,f["library_id"],write)
        rows=[]
        for k in sorted(keys):
            d=self.repo._doc(c,k,lock=True)
            if d["library_id"]!=f["library_id"]:raise KeyError(k)
            old=c.execute(select(values).where(values.c.document_id==k,values.c.field_id==field)).mappings().one_or_none()
            rows.append({"id":k,"revision":d["revision"],"old":old["value"] if old else None,"generation":old["generation"] if old else 0})
        return f,rows
    def _plan(self,c,u,field,keys,value):
        if not 1<=len(keys)<=100 or len(set(keys))!=len(keys):raise ValueError("invalid batch")
        f,rows=self._snapshot(c,u,field,keys)
        new=None if value is None else encode(f["kind"],value)
        payload={"actor":u,"field":field,"rows":rows,"new":new}
        token=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        return payload,token
    def preview(self,u,field,keys,value):
        with self.sec.lock,self.tx() as c:
            payload,token=self._plan(c,u,field,keys,value)
            return {"digest":token,"rows":payload["rows"],"changed":sum(r["old"]!=payload["new"] for r in payload["rows"])}
    def apply(self,u,field,keys,value,expected_digest):
        with self.sec.lock,self.tx() as c:
            payload,token=self._plan(c,u,field,keys,value)
            if token!=expected_digest:raise Conflict("batch changed; preview again")
            changed=0
            for r in payload["rows"]:
                if r["old"]==payload["new"]:continue
                c.execute(delete(values).where(values.c.document_id==r["id"],values.c.field_id==field))
                c.execute(insert(values).values(document_id=r["id"],field_id=field,value=payload["new"],generation=r["generation"]+1))
                changed+=1
            return changed
    def read(self,u,k):
        with self.sec.lock:
            self.sec.document(u,k)
            with self.db.connect() as c:return {r.field_id:json.loads(r.value) for r in c.execute(select(values).where(values.c.document_id==k,values.c.value.is_not(None)))}
    def name_version(self,u,k,rev,name,note=""):
        name=name.strip()
        if not 1<=len(name)<=128 or len(note)>4096:raise ValueError("invalid version label")
        with self.sec.lock:
            self.sec.document(u,k,True)
            with self.tx() as c:
                self.repo._doc(c,k,lock=True)
                c.execute(select(versions).where(versions.c.document_id==k,versions.c.number==rev)).one()
                c.execute(delete(labels).where(labels.c.document_id==k,labels.c.revision==rev))
                c.execute(insert(labels).values(document_id=k,revision=rev,name=name,note=note))
    def history(self,u,k):
        with self.sec.lock:
            self.sec.document(u,k)
            with self.db.connect() as c:
                return [dict(r) for r in c.execute(select(versions.c.number,versions.c.sha256,labels.c.name,labels.c.note).outerjoin(labels,(labels.c.document_id==versions.c.document_id)&(labels.c.revision==versions.c.number)).where(versions.c.document_id==k).order_by(versions.c.number)).mappings()]
    def restore_version(self,u,k,rev,expected):
        with self.sec.lock:
            self.sec.document(u,k,True)
            with self.tx() as c:
                d=self.repo._doc(c,k,lock=True)
                if d["revision"]!=expected:raise Conflict("stale revision")
                sha=c.execute(select(versions.c.sha256).where(versions.c.document_id==k,versions.c.number==rev)).scalar_one()
                data=self.repo.storage.get(sha)
                if hashlib.sha256(data).hexdigest()!=sha:raise IOError("corrupt content")
                c.execute(insert(versions).values(document_id=k,number=expected+1,sha256=sha))
                c.execute(update(docs).where(docs.c.id==k).values(revision=expected+1))
                return expected+1
