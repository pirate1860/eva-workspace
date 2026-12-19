"""Bounded staging-to-S3 proof of concept, single process only."""
from bootstrap import metadata
from engine import Transfer,sessions,parts,hash_file
from repository import Conflict
from sqlalchemy import select,update
from hashlib import sha256
class S3Transfer(Transfer):
    def __init__(self,repo,staging,create_schema=True):
        super().__init__(repo,staging,max_size=32*1024*1024,create_schema=create_schema)
    def complete(self,owner,sid):
        with self.lock,self.engine.begin() as c:
            s=self._session(c,owner,sid)
            if s["state"]=="COMMITTED":return s["document_id"]
            if s["state"]!="OPEN":raise Conflict("not open")
            rows=list(c.execute(select(parts).where(parts.c.session_id==sid).order_by(parts.c.number)).mappings())
            total=(s["size"]+s["part_size"]-1)//s["part_size"]
            if [r["number"] for r in rows]!=list(range(total)):raise Conflict("missing parts")
            data=bytearray()
            for row in rows:
                with self._path(sid,row["number"]).open("rb") as f:
                    piece=f.read(row["size"]+1)
                if len(piece)!=row["size"] or sha256(piece).hexdigest()!=row["sha256"]:raise IOError("part corrupted")
                data.extend(piece)
                if len(data)>self.max_size:raise ValueError("size limit")
            if len(data)!=s["size"] or sha256(data).hexdigest()!=s["expected_hash"]:raise ValueError("whole file integrity")
            digest=self.repo.storage.put(bytes(data))
            if digest!=s["expected_hash"]:raise IOError("storage returned wrong digest")
            doc=self.repo._create(c,s["library_id"],s["group_id"],s["name"],digest,len(data))
            c.execute(update(sessions).where(sessions.c.id==sid).values(state="COMMITTED",document_id=doc))
            return doc
    def reconcile(self):
        raise NotImplementedError("S3 inventory reconciliation requires separate validation")
