"""Single-process transfer experiment. No network authentication or automatic GC."""
from pathlib import Path
from hashlib import sha256
from uuid import uuid4
from threading import RLock
import os, tempfile, re
from sqlalchemy import Table, Column, String, Integer, BigInteger, ForeignKey, CheckConstraint, select, insert, update
from schema import metadata, groups, docs, blobs, versions
from storage import keypath
from repository import Conflict

sessions=Table("upload_sessions",metadata,
    Column("id",String(36),primary_key=True),Column("owner",String(128),nullable=False),
    Column("library_id",String(36),nullable=False),Column("group_id",String(36),ForeignKey("groups.id"),nullable=False),
    Column("name",String(255),nullable=False),Column("size",BigInteger,nullable=False),
    Column("expected_hash",String(64),nullable=False),Column("part_size",Integer,nullable=False),
    Column("state",String(16),nullable=False),Column("document_id",String(36),ForeignKey("documents.id")),
    CheckConstraint("size >= 0"),CheckConstraint("part_size > 0"),
    CheckConstraint("state in ('OPEN','COMMITTED','ABORTED')"))
parts=Table("upload_parts",metadata,Column("session_id",String(36),ForeignKey("upload_sessions.id"),primary_key=True),
    Column("number",Integer,primary_key=True),Column("size",Integer,nullable=False),Column("sha256",String(64),nullable=False),
    CheckConstraint("number >= 0"),CheckConstraint("size > 0"))

def hash_file(path):
    h=sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def atomic_write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

class Transfer:
    def __init__(self,repo,staging,max_size=2**40,create_schema=True):
        self.repo=repo; self.engine=repo.engine; self.staging=Path(staging)
        self.max_size=max_size; self.lock=RLock()
        self.staging.mkdir(parents=True,exist_ok=True)
        if create_schema:metadata.create_all(self.engine)
    def _session(self,c,owner,sid):
        row=c.execute(select(sessions).where(sessions.c.id==sid,sessions.c.owner==owner)).mappings().one_or_none()
        if row is None: raise KeyError("session")
        return row
    def start(self,owner,library,group,name,size,expected_hash,part_size=1024*1024):
        if not owner or len(owner)>128 or not name or len(name)>255: raise ValueError("invalid owner or name")
        if not 0<=size<=self.max_size or not 1<=part_size<=16*1024*1024: raise ValueError("invalid size")
        if not re.fullmatch(r"[0-9a-f]{64}",expected_hash): raise ValueError("invalid SHA-256")
        if (size+part_size-1)//part_size>10000: raise ValueError("too many parts")
        sid=str(uuid4())
        with self.lock,self.engine.begin() as c:
            if c.execute(select(groups.c.library_id).where(groups.c.id==group)).scalar_one_or_none()!=library: raise ValueError("invalid group")
            c.execute(insert(sessions).values(id=sid,owner=owner,library_id=library,group_id=group,name=name,size=size,expected_hash=expected_hash,part_size=part_size,state="OPEN"))
        return sid
    def _path(self,sid,n): return self.staging/sid/str(n)
    def status(self,owner,sid):
        with self.lock,self.engine.connect() as c:
            s=dict(self._session(c,owner,sid))
            s["parts"]=[dict(x) for x in c.execute(select(parts).where(parts.c.session_id==sid).order_by(parts.c.number)).mappings()]
            return s
    def put_part(self,owner,sid,n,data,checksum):
        with self.lock,self.engine.begin() as c:
            s=self._session(c,owner,sid)
            if s["state"]!="OPEN": raise Conflict("not open")
            total=(s["size"]+s["part_size"]-1)//s["part_size"]
            if not 0<=n<total: raise ValueError("invalid part number")
            expected=min(s["part_size"],s["size"]-n*s["part_size"])
            if len(data)!=expected or sha256(data).hexdigest()!=checksum: raise ValueError("part integrity")
            old=c.execute(select(parts).where(parts.c.session_id==sid,parts.c.number==n)).mappings().one_or_none()
            path=self._path(sid,n)
            if old:
                if old["sha256"]!=checksum: raise Conflict("different part already recorded")
                if not path.exists() or hash_file(path)!=checksum: atomic_write(path,data)
                return
            atomic_write(path,data)
            c.execute(insert(parts).values(session_id=sid,number=n,size=len(data),sha256=checksum))
    def complete(self,owner,sid):
        with self.lock,self.engine.begin() as c:
            s=self._session(c,owner,sid)
            if s["state"]=="COMMITTED": return s["document_id"]
            if s["state"]!="OPEN": raise Conflict("not open")
            rows=list(c.execute(select(parts).where(parts.c.session_id==sid).order_by(parts.c.number)).mappings())
            total=(s["size"]+s["part_size"]-1)//s["part_size"]
            if [r["number"] for r in rows]!=list(range(total)): raise Conflict("missing parts")
            target=self.repo.storage.root/keypath(s["expected_hash"])
            target.parent.mkdir(parents=True,exist_ok=True)
            fd,tmp=tempfile.mkstemp(dir=target.parent)
            try:
                h=sha256(); size=0
                with os.fdopen(fd,"wb") as out:
                    for row in rows:
                        ph=sha256(); ps=0
                        with self._path(sid,row["number"]).open("rb") as inp:
                            for chunk in iter(lambda:inp.read(1024*1024),b""):
                                ph.update(chunk); h.update(chunk); out.write(chunk); size+=len(chunk); ps+=len(chunk)
                        if ph.hexdigest()!=row["sha256"] or ps!=row["size"]: raise IOError("part corrupted")
                    out.flush(); os.fsync(out.fileno())
                if size!=s["size"] or h.hexdigest()!=s["expected_hash"]: raise ValueError("whole file integrity")
                if target.exists():
                    if hash_file(target)!=s["expected_hash"]: raise IOError("existing blob corrupted")
                else: os.replace(tmp,target)
                # Same DB transaction for document registration and session commit.
                doc=self.repo._create(c,s["library_id"],s["group_id"],s["name"],s["expected_hash"],size)
                c.execute(update(sessions).where(sessions.c.id==sid).values(state="COMMITTED",document_id=doc))
                return doc
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
    def abort(self,owner,sid):
        with self.lock,self.engine.begin() as c:
            s=self._session(c,owner,sid)
            if s["state"]=="COMMITTED": raise Conflict("already committed")
            c.execute(update(sessions).where(sessions.c.id==sid).values(state="ABORTED"))
    def reconcile(self):
        """Read-only inventory; no deletion, no claim of concurrent consistency."""
        with self.lock,self.engine.connect() as c:
            registered=set(c.execute(select(blobs.c.sha256)).scalars())
            referenced=set(c.execute(select(versions.c.sha256)).scalars())
            pending=set(c.execute(select(sessions.c.expected_hash).where(sessions.c.state=="OPEN")).scalars())
        physical=set()
        for f in self.repo.storage.root.glob("objects/sha256/*/*/*"):
            if f.is_file() and re.fullmatch(r"[0-9a-f]{64}",f.name) and f==self.repo.storage.root/keypath(f.name): physical.add(f.name)
        return {"missing":sorted(referenced-physical),"unregistered":sorted(physical-registered),
                "pending":sorted(pending),"review_only":sorted(physical-registered-pending)}
