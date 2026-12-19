from uuid import uuid4
from sqlalchemy import select, insert, update, delete, event
from schema import metadata,libraries,groups,blobs,docs,placements,versions
from storage import digest
class Conflict(ValueError): pass
def uid(): return str(uuid4())
def configure(engine):
    if engine.dialect.name=="sqlite":
        @event.listens_for(engine,"connect")
        def fk(dbapi, record): dbapi.execute("PRAGMA foreign_keys=ON")
    metadata.create_all(engine)
class Repository:
    def __init__(self,engine,storage): self.engine=engine; self.storage=storage
    def library(self,name):
        k=uid()
        with self.engine.begin() as c: c.execute(insert(libraries).values(id=k,name=name))
        return k
    def group(self,lib,name):
        k=uid()
        with self.engine.begin() as c: c.execute(insert(groups).values(id=k,library_id=lib,name=name))
        return k
    def _doc(self,c,k,active=True,lock=False):
        q=select(docs).where(docs.c.id==k)
        if lock: q=q.with_for_update()
        d=c.execute(q).mappings().one_or_none()
        if d is None or (active and d["trashed"]): raise KeyError(k)
        return d
    def _blob(self,c,key,size):
        # Atomic conflict-safe insert for target PG and SQLite test dialect.
        if c.dialect.name=="postgresql":
            from sqlalchemy.dialects.postgresql import insert as upsert
        elif c.dialect.name=="sqlite":
            from sqlalchemy.dialects.sqlite import insert as upsert
        else: raise ValueError("unsupported dialect")
        c.execute(upsert(blobs).values(sha256=key,size_bytes=size).on_conflict_do_nothing(index_elements=["sha256"]))
        if c.execute(select(blobs.c.size_bytes).where(blobs.c.sha256==key)).scalar_one()!=size:
            raise IOError("blob size mismatch")
    def _create(self,c,lib,group,name,key,size):
        self._blob(c,key,size)
        k=uid()
        c.execute(insert(docs).values(id=k,library_id=lib,name=name,revision=0,trashed=False))
        c.execute(insert(versions).values(document_id=k,number=0,sha256=key))
        c.execute(insert(placements).values(document_id=k,group_id=group,library_id=lib))
        return k
    def create(self,lib,group,name,data):
        key=self.storage.put(data)
        with self.engine.begin() as c: return self._create(c,lib,group,name,key,len(data))
    def replicate(self,k,group):
        with self.engine.begin() as c:
            d=self._doc(c,k,lock=True)
            if not c.execute(select(placements).where(placements.c.document_id==k,placements.c.group_id==group)).first():
                c.execute(insert(placements).values(document_id=k,group_id=group,library_id=d["library_id"]))
    def duplicate(self,k,group):
        with self.engine.begin() as c:
            d=self._doc(c,k,lock=True)
            target=c.execute(select(groups.c.library_id).where(groups.c.id==group)).scalar_one()
            key=c.execute(select(versions.c.sha256).where(versions.c.document_id==k,versions.c.number==d["revision"])).scalar_one()
            size=c.execute(select(blobs.c.size_bytes).where(blobs.c.sha256==key)).scalar_one()
            return self._create(c,target,group,d["name"],key,size)
    def edit(self,k,data,expected):
        key=self.storage.put(data)
        with self.engine.begin() as c:
            d=self._doc(c,k,lock=True)
            if d["revision"]!=expected: raise Conflict("stale revision")
            old=c.execute(select(versions.c.sha256).where(versions.c.document_id==k,versions.c.number==expected)).scalar_one()
            if old==key: return expected
            self._blob(c,key,len(data))
            result=c.execute(update(docs).where(docs.c.id==k,docs.c.revision==expected,docs.c.trashed==False).values(revision=expected+1))
            if result.rowcount!=1: raise Conflict("stale revision")
            c.execute(insert(versions).values(document_id=k,number=expected+1,sha256=key))
            return expected+1
    def remove(self,k,group):
        with self.engine.begin() as c:
            self._doc(c,k,lock=True)
            if c.execute(delete(placements).where(placements.c.document_id==k,placements.c.group_id==group)).rowcount!=1: raise KeyError(group)
            if not c.execute(select(placements).where(placements.c.document_id==k)).first():
                c.execute(update(docs).where(docs.c.id==k).values(trashed=True))
    def restore(self,k,group):
        with self.engine.begin() as c:
            d=self._doc(c,k,active=False,lock=True)
            if not d["trashed"]: raise Conflict("not trashed")
            c.execute(insert(placements).values(document_id=k,group_id=group,library_id=d["library_id"]))
            c.execute(update(docs).where(docs.c.id==k).values(trashed=False))
    def read(self,k,number=None):
        with self.engine.connect() as c:
            d=self._doc(c,k)
            key=c.execute(select(versions.c.sha256).where(versions.c.document_id==k,versions.c.number==(d["revision"] if number is None else number))).scalar_one()
        return self.storage.get(key)
    def info(self,k):
        with self.engine.connect() as c: return dict(self._doc(c,k,active=False))
    def list_group(self,g):
        with self.engine.connect() as c: return list(c.execute(select(placements.c.document_id).where(placements.c.group_id==g)).scalars())
