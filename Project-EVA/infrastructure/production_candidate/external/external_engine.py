"""Read-only external registry candidate; trusted local operator, POSIX only."""
import os,stat,hashlib,uuid
from pathlib import Path,PurePosixPath
from contextlib import contextmanager
from sqlalchemy import MetaData,Table,Column,String,Text,Integer,BigInteger,ForeignKey,UniqueConstraint,select,insert,update
from bootstrap import metadata as core_metadata
from processing import extract,MAX_BYTES
from search_engine import norm
metadata=MetaData()
roots=Table("external_roots",metadata,Column("id",String(36),primary_key=True),Column("library_id",String(36),nullable=False),Column("path",Text,nullable=False),Column("device",BigInteger,nullable=False),Column("inode",BigInteger,nullable=False),UniqueConstraint("library_id","path"))
files=Table("external_files",metadata,Column("id",String(36),primary_key=True),Column("root_id",String(36),ForeignKey("external_roots.id"),nullable=False),Column("relative_path",Text,nullable=False),Column("device",BigInteger,nullable=False),Column("inode",BigInteger,nullable=False),Column("sha256",String(64),nullable=False),Column("size",BigInteger,nullable=False),Column("mtime_ns",BigInteger,nullable=False),Column("state",String(16),nullable=False),Column("revision",Integer,nullable=False),Column("text",Text,nullable=False),Column("extraction_state",String(32),nullable=False),UniqueConstraint("root_id","relative_path"))
def uid():return str(uuid.uuid4())
def supported():
    return os.name=="posix" and hasattr(os,"O_NOFOLLOW") and os.open in os.supports_dir_fd and os.listdir in os.supports_fd
def components(path):
    if not path or path.startswith("/") or "\\" in path or any(x in ("",".","..") for x in path.split("/")):raise ValueError("invalid relative path")
    return path.split("/")
@contextmanager
def root_fd(path):
    if not supported():raise RuntimeError("descriptor-relative platform unavailable")
    if not Path(path).is_absolute():raise ValueError("absolute root required")
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    fd=os.open("/",flags)
    try:
        for part in Path(path).parts[1:]:
            if part in (".",".."):raise ValueError("invalid root")
            nxt=os.open(part,flags,dir_fd=fd);os.close(fd);fd=nxt
        yield fd
    finally:os.close(fd)
def read_file(fd,rel):
    parts=components(rel);parent=os.dup(fd)
    try:
        for part in parts[:-1]:
            nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=nxt
        f=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
        try:
            a=os.fstat(f)
            if not stat.S_ISREG(a.st_mode) or a.st_nlink!=1 or a.st_size>MAX_BYTES:raise ValueError("unsupported file or size")
            chunks=[];total=0
            while True:
                b=os.read(f,1024*1024)
                if not b:break
                total+=len(b)
                if total>MAX_BYTES:raise ValueError("file size limit")
                chunks.append(b)
            z=os.fstat(f)
            if (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)!=(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns) or total!=a.st_size:raise ValueError("file changed during read")
            data=b"".join(chunks)
            return dict(device=a.st_dev,inode=a.st_ino,size=total,mtime_ns=a.st_mtime_ns,sha256=hashlib.sha256(data).hexdigest()),data
        finally:os.close(f)
    finally:os.close(parent)
def walk(fd,prefix="",depth=0,budget=None,device=None):
    if budget is None:budget=[0]
    if device is None:device=os.fstat(fd).st_dev
    if depth>16:raise ValueError("depth limit")
    for name in sorted(os.listdir(fd)):
        budget[0]+=1
        if budget[0]>2000:raise ValueError("directory entry budget")
        rel=prefix+name
        components(rel)
        st=os.stat(name,dir_fd=fd,follow_symlinks=False)
        if st.st_dev!=device:continue
        if stat.S_ISDIR(st.st_mode):
            child=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            try:yield from walk(child,rel+"/",depth+1,budget,device)
            finally:os.close(child)
        elif stat.S_ISREG(st.st_mode):yield rel
class Registry:
    def __init__(self,db,sec,allowed_roots):
        self.db=db;self.sec=sec;self.allowed={str(Path(x)) for x in allowed_roots}
    def register(self,user,lib,path):
        path=str(Path(path))
        if path not in self.allowed:raise ValueError("root not allowlisted")
        with self.sec.lock:
            self.sec.require(user,lib,True)
            with root_fd(path) as fd:s=os.fstat(fd)
            with self.db.begin() as c:
                old=c.execute(select(roots).where(roots.c.library_id==lib,roots.c.path==path)).mappings().one_or_none()
                if old:
                    if (old["device"],old["inode"])!=(s.st_dev,s.st_ino):raise ValueError("root identity changed")
                    return old["id"]
                k=uid();c.execute(insert(roots).values(id=k,library_id=lib,path=path,device=s.st_dev,inode=s.st_ino));return k
    def root(self,c,user,key,write=False):
        r=c.execute(select(roots).where(roots.c.id==key)).mappings().one()
        self.sec.require(user,r["library_id"],write)
        if r["path"] not in self.allowed:raise ValueError("root no longer allowlisted")
        return dict(r)
    def scan(self,user,key):
        with self.sec.lock:
            with self.db.connect() as c:r=self.root(c,user,key,True)
            found={};blocked=set();budget=0
            try:
                with root_fd(r["path"]) as fd:
                    st=os.fstat(fd)
                    if (st.st_dev,st.st_ino)!=(r["device"],r["inode"]):raise OSError("root replaced")
                    for rel in walk(fd):
                        if len(found)+len(blocked)>=500:raise ValueError("file count limit")
                        try:info,data=read_file(fd,rel)
                        except (OSError,ValueError):blocked.add(rel);continue
                        budget+=len(data)
                        if budget>64*1024*1024:raise ValueError("scan byte budget")
                        mime,state,text=extract(data,rel)
                        found[rel]={**info,"text":text if state in ("READY","EMPTY") else "","extraction_state":state}
            except OSError:
                with self.db.begin() as c:c.execute(update(files).where(files.c.root_id==key).values(state="OFFLINE"))
                return {"state":"OFFLINE","count":0}
            with self.db.begin() as c:
                old={x["relative_path"]:dict(x) for x in c.execute(select(files).where(files.c.root_id==key)).mappings()}
                # Match only unique missing identity + same hash, avoiding ambiguous move inference.
                for rel,info in found.items():
                    prev=old.get(rel)
                    if prev is None:
                        matches=[x for path,x in old.items() if path not in found and path not in blocked and (x["device"],x["inode"],x["sha256"])==(info["device"],info["inode"],info["sha256"])]
                        if len(matches)==1:
                            prev=matches[0];old.pop(prev["relative_path"])
                    if prev:
                        rev=prev["revision"]+int(prev["sha256"]!=info["sha256"])
                        c.execute(update(files).where(files.c.id==prev["id"]).values(relative_path=rel,state="AVAILABLE",revision=rev,**info))
                    else:c.execute(insert(files).values(id=uid(),root_id=key,relative_path=rel,state="AVAILABLE",revision=0,**info))
                for rel,prev in old.items():
                    if rel not in found:c.execute(update(files).where(files.c.id==prev["id"]).values(state="BLOCKED" if rel in blocked else "MISSING"))
            return {"state":"AVAILABLE","count":len(found),"blocked":len(blocked)}
    def search(self,user,key,query):
        term=norm(query)
        if not term or len(term)>256:raise ValueError("query limit")
        with self.sec.lock,self.db.connect() as c:
            self.root(c,user,key)
            rows=c.execute(select(files).where(files.c.root_id==key,files.c.state=="AVAILABLE").order_by(files.c.relative_path)).mappings()
            return [{"id":x["id"],"path":x["relative_path"],"revision":x["revision"]} for x in rows if term in norm(x["relative_path"]) or (x["extraction_state"]=="READY" and term in norm(x["text"]))]
    def inventory(self,user,key):
        with self.sec.lock,self.db.connect() as c:
            self.root(c,user,key)
            return [{k:v for k,v in x.items() if k!="text"} for x in c.execute(select(files).where(files.c.root_id==key).order_by(files.c.relative_path)).mappings()]
