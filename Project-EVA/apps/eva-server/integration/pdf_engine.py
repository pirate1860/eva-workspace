"""Trusted-sample PDF laboratory; native rendering is not a sandbox."""
from io import BytesIO
from contextlib import contextmanager
import shutil,subprocess,math
import pypdfium2 as pdfium
from sqlalchemy import Table,Column,String,Integer,Float,Text,ForeignKeyConstraint,select,insert,delete,CheckConstraint
from schema import metadata,versions,blobs
from repository import uid
from fastapi import Request,HTTPException,Query
from fastapi.responses import Response
from pydantic import BaseModel,Field
from typing import Literal

annotations=Table("pdf_annotations",metadata,
    Column("id",String(36),primary_key=True),
    Column("document_id",String(36),nullable=False),
    Column("revision",Integer,nullable=False),
    Column("page",Integer,nullable=False),
    Column("kind",String(16),nullable=False),
    Column("x",Float,nullable=False),Column("y",Float,nullable=False),
    Column("w",Float,nullable=False),Column("h",Float,nullable=False),
    Column("note",Text,nullable=False),
    ForeignKeyConstraint(["document_id","revision"],["document_versions.document_id","document_versions.number"]),
    CheckConstraint("page >= 0 AND x >= 0 AND y >= 0 AND w > 0 AND h > 0 AND x+w <= 1 AND y+h <= 1"))
TABLES=[annotations]
class Annotation(BaseModel):
    expected_revision:int=Field(ge=0)
    page:int=Field(ge=0,le=99)
    kind:Literal["highlight","note"]
    x:float=Field(ge=0,lt=1,allow_inf_nan=False)
    y:float=Field(ge=0,lt=1,allow_inf_nan=False)
    w:float=Field(gt=0,le=1,allow_inf_nan=False)
    h:float=Field(gt=0,le=1,allow_inf_nan=False)
    note:str=Field(default="",max_length=4096)

@contextmanager
def open_pdf(data):
    if not data.startswith(b"%PDF-"):raise HTTPException(415,"not a PDF")
    if len(data)>16*1024*1024:raise HTTPException(413,"PDF input limit")
    try:doc=pdfium.PdfDocument(data)
    except Exception:raise HTTPException(422,"PDF cannot be opened")
    try:
        if len(doc)>100:raise HTTPException(413,"PDF page count limit")
        yield doc
    finally:doc.close()

def page_png(doc,index,scale=1.5):
    if not 0<=index<len(doc):raise HTTPException(404,"page not found")
    page=doc[index]
    try:
        w,h=page.get_size()
        if not all(math.isfinite(z) and 0<z<=10000 for z in (w,h)) or math.ceil(w*scale)*math.ceil(h*scale)>8_000_000:raise HTTPException(413,"render pixel limit")
        bitmap=page.render(scale=scale)
        try:
            image=bitmap.to_pil();out=BytesIO()
            try:image.save(out,format="PNG");return out.getvalue()
            finally:image.close()
        finally:bitmap.close()
    finally:page.close()

def ocr_png(png,lang):
    if lang not in ("eng","chi_sim","eng+chi_sim"):raise HTTPException(400,"unsupported language")
    exe=shutil.which("tesseract")
    if not exe:raise HTTPException(503,"OCR executable unavailable")
    try:
        r=subprocess.run([exe,"stdin","stdout","-l",lang,"--psm","6"],input=png,capture_output=True,timeout=20)
    except subprocess.TimeoutExpired:raise HTTPException(504,"OCR timeout")
    if r.returncode:raise HTTPException(503,"OCR engine or language unavailable")
    text=r.stdout.decode("utf-8",errors="replace")
    return {"text":text[:100000],"state":"TRUNCATED" if len(text)>100000 else "READY" if text.strip() else "EMPTY","language":lang}

def install(app,db,repo,sec,authorized):
    def process(data,op,**args):
        if getattr(app.state,"parser_mode","inline")=="process":
            from pdf_process_v0910 import call_pdf
            return call_pdf(data,op,timeout=app.state.parser_timeout,**args)
        with open_pdf(data) as doc:
            if op=="info":return {"pages":len(doc)}
            if op=="render":return page_png(doc,args["page"])
            if op=="ocr":return ocr_png(page_png(doc,args["page"],2),args["language"])
            raise ValueError("invalid PDF operation")

    def current(u,key,write=False):
        sec.document(u,key,write)
        with db.connect() as c:
            d=repo._doc(c,key)
            k=c.execute(select(versions.c.sha256).where(versions.c.document_id==key,versions.c.number==d["revision"])).scalar_one()
            size=c.execute(select(blobs.c.size_bytes).where(blobs.c.sha256==k)).scalar_one()
        if size>16*1024*1024:raise HTTPException(413,"PDF input limit")
        return d["revision"],repo.storage.get(k)
    @app.get("/documents/{key}/pdf")
    def info(key:str,req:Request):
        def op(u):
            rev,data=current(u,key)
            return {"revision":rev,**process(data,"info"),"coordinate_system":"normalized rendered page, top-left"}
        return authorized(req,"pdf_info",key,op)
    @app.get("/documents/{key}/pdf/pages/{page}")
    def render(key:str,page:int,req:Request,revision:int=Query(ge=0)):
        def op(u):
            rev,data=current(u,key)
            if rev!=revision:raise HTTPException(409,"revision changed")
            png=process(data,"render",page=page)
            return Response(png,media_type="image/png")
        return authorized(req,"pdf_render",key,op)
    @app.get("/documents/{key}/pdf/annotations")
    def listing(key:str,req:Request,revision:int|None=Query(default=None,ge=0)):
        def op(u):
            rev,data=current(u,key)
            if revision is not None and rev!=revision:raise HTTPException(409,"revision changed")
            process(data,"info")
            with db.connect() as c:return [dict(r) for r in c.execute(select(annotations).where(annotations.c.document_id==key,annotations.c.revision==rev).order_by(annotations.c.page,annotations.c.id)).mappings()]
        return authorized(req,"pdf_annotations",key,op)
    @app.post("/documents/{key}/pdf/annotations",status_code=201)
    def add(key:str,x:Annotation,req:Request):
        def op(u):
            rev,data=current(u,key,True)
            if rev!=x.expected_revision:raise HTTPException(409,"revision changed")
            if x.x+x.w>1 or x.y+x.h>1:raise HTTPException(400,"rectangle outside page")
            if x.page>=process(data,"info")["pages"]:raise HTTPException(404,"page not found")
            row={"id":uid(),"document_id":key,"revision":rev,**x.model_dump(exclude={"expected_revision"})}
            with db.begin() as c:c.execute(insert(annotations).values(**row))
            return row
        return authorized(req,"pdf_annotation_add",key,op)
    @app.delete("/documents/{key}/pdf/annotations/{aid}")
    def remove(key:str,aid:str,req:Request,revision:int=Query(ge=0)):
        def op(u):
            rev,data=current(u,key,True)
            if rev!=revision:raise HTTPException(409,"revision changed")
            with db.begin() as c:
                r=c.execute(delete(annotations).where(annotations.c.id==aid,annotations.c.document_id==key,annotations.c.revision==rev))
                if not r.rowcount:raise HTTPException(404,"annotation not found")
            return {"ok":True}
        return authorized(req,"pdf_annotation_delete",key,op)
    @app.post("/documents/{key}/pdf/pages/{page}/ocr")
    def ocr(key:str,page:int,req:Request,revision:int=Query(ge=0),lang:str="eng"):
        def op(u):
            rev,data=current(u,key,True)
            if rev!=revision:raise HTTPException(409,"revision changed")
            return {"revision":rev,"page":page,**process(data,"ocr",page=page,language=lang)}
        return authorized(req,"pdf_ocr",key,op)
