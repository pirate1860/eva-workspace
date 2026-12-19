"""Trusted PDF OCR candidate, internal operator interface only."""
import hashlib,json
from io import BytesIO
from sqlalchemy import MetaData,Table,Column,String,Integer,Text,select,insert,delete,and_
from bootstrap import metadata as core_metadata
from schema import docs,versions,blobs
from pdf_engine import open_pdf,page_png,ocr_png
from pypdf import PdfReader
from processing import PARSER_VERSION
from jobs.worker import PermanentError
from search.index_engine import current
metadata=MetaData()
pages=Table("ocr_pages",metadata,Column("document_id",String(36),primary_key=True),
    Column("revision",Integer,primary_key=True),Column("sha256",String(64),primary_key=True),
    Column("language",String(32),primary_key=True),Column("page",Integer,primary_key=True),
    Column("engine",String(64),nullable=False),Column("state",String(32),nullable=False),
    Column("text",Text,nullable=False),Column("page_count",Integer,nullable=False))
ENGINE="tesseract-pdfium-v1"
PROCESS_ENGINE="tesseract-process-v1"
def identity(c,key,lock=False):
    q=select(docs.c.id,docs.c.revision,docs.c.name,versions.c.sha256,blobs.c.size_bytes).join(versions,and_(versions.c.document_id==docs.c.id,versions.c.number==docs.c.revision)).join(blobs,blobs.c.sha256==versions.c.sha256).where(docs.c.id==key,docs.c.trashed==False)
    if lock and c.dialect.name=="postgresql":q=q.with_for_update(of=docs)
    row=c.execute(q).mappings().one_or_none()
    return dict(row) if row else None
def enqueue_ocr(queue,sec,user,key,language="eng",mode="inline",repair=False):
    if language not in ("eng","chi_sim","eng+chi_sim"):raise ValueError("unsupported language")
    if mode not in ("inline","process"):raise ValueError("unsupported OCR mode")
    with sec.lock:
        sec.document(user,key,True)
        with queue.engine.connect() as c:r=identity(c,key)
        if not r:raise KeyError(key)
        payload={"source":r,"language":language,"actor":user,"parser_mode":mode}
        token=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
        key_id=queue.enqueue("ocr:"+token,"ocr_pdf",payload)
        if not repair:return key_id
        # Follow existing deterministic successors before checking terminal results.
        from jobs.job_queue import jobs
        expected_engine=PROCESS_ENGINE if mode=="process" else ENGINE
        for _ in range(100):
            successor="ocr-repair:"+key_id+":"+token
            with queue.engine.connect() as c:
                next_id=c.execute(select(jobs.c.id).where(jobs.c.dedup_key==successor)).scalar_one_or_none()
            if next_id:
                key_id=next_id
                continue
            status=queue.status(key_id)
            if status["state"] not in ("FAILED","CANCELLED","SUCCEEDED"):return key_id
            if status["state"]=="SUCCEEDED":
                with queue.engine.connect() as c:
                    rows=list(c.execute(select(pages).where(pages.c.document_id==key,pages.c.revision==r["revision"],pages.c.sha256==r["sha256"],pages.c.language==language,pages.c.engine==expected_engine).order_by(pages.c.page)).mappings())
                # TRUNCATED is a valid terminal OCR output, not a reason to loop.
                if rows and len(rows)==rows[0]["page_count"] and all(x["page"]==i and x["page_count"]==len(rows) and x["state"] in ("NATIVE","READY","EMPTY","TRUNCATED") for i,x in enumerate(rows)):return key_id
            return queue.rebuild(key_id,successor,"ocr_pdf",payload)
        raise ValueError("OCR repair history limit")
def handler(engine,repo,sec,recognize=ocr_png,process_timeout=None):
    def build(payload):
        mode="process" if process_timeout is not None else "inline"
        if payload.get("parser_mode","inline")!=mode:raise PermanentError()
        r=payload["source"];key=r["id"];lang=payload["language"];user=payload["actor"]
        with sec.lock:
            sec.document(user,key,True)
            with engine.connect() as c:
                if identity(c,key)!=r:return {"outcome":"stale"},None
        if r["size_bytes"]>16*1024*1024:raise PermanentError()
        data=repo.storage.get(r["sha256"])
        if hashlib.sha256(data).hexdigest()!=r["sha256"]:raise PermanentError()
        if process_timeout is not None:
            from pdf_process_v0910 import call_pdf
            result=call_pdf(data,"recognize",timeout=process_timeout,language=lang)
            records=[dict(document_id=key,revision=r["revision"],sha256=r["sha256"],language=lang,page=i,engine=PROCESS_ENGINE,state=item["state"],text=item["text"],page_count=len(result["records"])) for i,item in enumerate(result["records"])]
        else:
            native=PdfReader(BytesIO(data))
            if native.is_encrypted or len(native.pages)>20:raise PermanentError()
            records=[]
            with open_pdf(data) as doc:
                if len(doc)!=len(native.pages):raise PermanentError()
                for i,page in enumerate(native.pages):
                    text=page.extract_text() or ""
                    if text.strip():result={"state":"NATIVE","text":text}
                    else:result=recognize(page_png(doc,i,2),lang)
                    if len(result["text"])>100000:result={"state":"TRUNCATED","text":result["text"][:100000]}
                    records.append(dict(document_id=key,revision=r["revision"],sha256=r["sha256"],language=lang,page=i,engine=ENGINE,state=result["state"],text=result["text"],page_count=len(doc)))
        def effect(c,job):
            # Core security checks on the same connection; never call separate write transactions here.
            from security import grants,users
            allowed=c.execute(select(grants.c.role).join(users,users.c.id==grants.c.user_id).join(docs,docs.c.library_id==grants.c.library_id).where(docs.c.id==key,grants.c.user_id==user,users.c.active==True)).scalar_one_or_none()
            if allowed not in ("owner","editor") or identity(c,key,True)!=r:raise RuntimeError("authorization or source changed")
            c.execute(delete(pages).where(pages.c.document_id==key,pages.c.revision==r["revision"],pages.c.sha256==r["sha256"],pages.c.language==lang))
            if records:c.execute(insert(pages),records)
        return {"outcome":"recognized","pages":len(records)},effect
    return build
def merged(c,key,base,language="eng",engine=ENGINE):
    """Only complete, nontruncated page sets may supply effective text."""
    if not base or base["mime"]!="application/pdf":return base
    rows=list(c.execute(select(pages).where(pages.c.document_id==key,pages.c.revision==base["revision"],pages.c.sha256==base["sha256"],pages.c.language==language,pages.c.engine==engine).order_by(pages.c.page)).mappings())
    if not rows:return base
    n=rows[0]["page_count"]
    if n!=len(rows) or [r["page"] for r in rows]!=list(range(n)) or any(r["page_count"]!=n or r["state"] not in ("NATIVE","READY","EMPTY") for r in rows):return base
    text="\n".join(r["text"] for r in rows)
    if len(text)>500000 or (base["text"].strip() and not text.strip()):return base
    return {**base,"text":text,"state":"READY" if text.strip() else "EMPTY","ocr_engine":engine,"ocr_language":language}

def source(c,key,lock=False,mode="inline"):
    from processing import parser_version
    base=current(c,key,lock,parser_version(mode))
    engine=PROCESS_ENGINE if mode=="process" else ENGINE
    first=merged(c,key,base,"eng",engine)
    if first and first["state"]=="READY" and first["text"].strip():return first
    for lang in ("chi_sim","eng+chi_sim"):
        candidate=merged(c,key,base,lang,engine)
        if candidate and candidate["state"]=="READY" and candidate["text"].strip():return candidate
    if mode=="process" and base and base["mime"]=="application/pdf" and base["state"]=="EMPTY":
        # A scanned PDF with no matching complete OCR page set has unknown body.
        if not first or first.get("ocr_engine")!=engine:
            return None
    return first
