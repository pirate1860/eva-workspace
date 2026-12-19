"""Bounded synchronous extraction experiment. Not a sandbox for untrusted files."""
from io import BytesIO
from zipfile import ZipFile
from pathlib import Path
from html.parser import HTMLParser
from defusedxml.ElementTree import fromstring
from sqlalchemy import Table,Column,String,Integer,Text,ForeignKeyConstraint,select,insert,delete
from schema import metadata,docs,versions,blobs
from fastapi import Request,HTTPException
import hashlib,stat
MAX_BYTES=16*1024*1024
MAX_TEXT=500000
PARSER_VERSION="1"
PROCESS_VERSION="1-process"
def parser_version(mode):return PROCESS_VERSION if mode=="process" else PARSER_VERSION
cache=Table("extracted_content",metadata,
    Column("document_id",String(36),primary_key=True),Column("revision",Integer,primary_key=True),
    Column("parser_version",String(16),primary_key=True),Column("sha256",String(64),nullable=False),
    Column("source_name",String(255),nullable=False),Column("mime",String(128),nullable=False),Column("state",String(32),nullable=False),Column("text",Text,nullable=False),
    ForeignKeyConstraint(["document_id","revision"],["document_versions.document_id","document_versions.number"]))
TABLES=[cache]
class HTMLText(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.skip=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"):self.skip+=1
        elif tag in ("p","div","br","li","h1","h2","h3","tr"):self.parts.append("\n")
    def handle_endtag(self,tag):
        if tag in ("script","style") and self.skip:self.skip-=1
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)
def archive(data):
    z=ZipFile(BytesIO(data))
    try:
        items=z.infolist()
        if len(items)>2000 or sum(x.file_size for x in items)>32*1024*1024:raise ValueError("archive limits")
        if len({x.filename for x in items})!=len(items):raise ValueError("duplicate entry")
        if any(x.flag_bits&1 or x.file_size>8*1024*1024 for x in items):raise ValueError("entry limits")
        return z
    except Exception:z.close();raise
def extract(data,name):
    mime="application/octet-stream";text=""
    if len(data)>MAX_BYTES:return mime,"TOO_LARGE",""
    try:
        if data.startswith(b"%PDF-"):
            mime="application/pdf"
            from pypdf import PdfReader
            pdf=PdfReader(BytesIO(data))
            if pdf.is_encrypted:return mime,"ENCRYPTED",""
            if len(pdf.pages)>100:return mime,"TOO_LARGE",""
            chunks=[];length=0
            for page in pdf.pages:
                t=page.extract_text() or "";chunks.append(t);length+=len(t)
                if length>MAX_TEXT:break
            text="\n".join(chunks)
        elif data.startswith(b"PK\x03\x04"):
            mime="application/zip"
            with archive(data) as z:
                names=set(z.namelist())
                if "word/document.xml" in names:
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    node=fromstring(z.read("word/document.xml"))
                    ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                    text="\n".join("".join(t.text or "" for t in par.iter(ns+"t")) for par in node.iter(ns+"p"))
                elif "xl/workbook.xml" in names:
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
                    shared=[]
                    if "xl/sharedStrings.xml" in names:
                        shared=["".join(t.text or "" for t in x.iter(ns+"t")) for x in fromstring(z.read("xl/sharedStrings.xml")).iter(ns+"si")]
                    out=[];length=0
                    for path in sorted(n for n in names if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")):
                        for row in fromstring(z.read(path)).iter(ns+"row"):
                            cells=[]
                            for cell in row.iter(ns+"c"):
                                v=cell.find(ns+"v");value=v.text or "" if v is not None else ""
                                if cell.get("t")=="s":value=shared[int(value)]
                                elif cell.get("t")=="inlineStr":value="".join(t.text or "" for t in cell.iter(ns+"t"))
                                cells.append(value)
                            line="\t".join(cells);out.append(line);length+=len(line)
                            if length>MAX_TEXT:break
                        if length>MAX_TEXT:break
                    text="\n".join(out)
                else:return mime,"UNSUPPORTED",""
        elif data.startswith(b"\x89PNG\r\n\x1a\n"):return "image/png","UNSUPPORTED",""
        elif data.startswith(b"\xff\xd8\xff"):return "image/jpeg","UNSUPPORTED",""
        else:
            suffix=Path(name).suffix.lower()
            if suffix not in (".txt",".md",".csv",".json",".html",".htm",".log"):return mime,"UNSUPPORTED",""
            if b"\x00" in data:return mime,"UNSUPPORTED",""
            text=data.decode("utf-8-sig")
            mime={".md":"text/markdown",".csv":"text/csv",".json":"application/json",".html":"text/html",".htm":"text/html"}.get(suffix,"text/plain")
            if mime=="text/html":
                parser=HTMLText();parser.feed(text);parser.close();text="".join(parser.parts)
        return mime,("TRUNCATED" if len(text)>MAX_TEXT else "READY" if text.strip() else "EMPTY"),text[:MAX_TEXT]
    except Exception:return mime,"FAILED",""
def observe_external(path):
    """Trusted operator only; read-only fingerprint, no registration or file deletion."""
    path=Path(path)
    before=path.stat()
    if not stat.S_ISREG(before.st_mode) or path.is_symlink():raise ValueError("regular file required")
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    after=path.stat()
    if (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):raise ValueError("changed during read")
    return {"size":after.st_size,"mtime_ns":after.st_mtime_ns,"sha256":h.hexdigest()}
def extract_for_app(app,data,name):
    if getattr(app.state,"parser_mode","inline")=="process":
        from parser_process_v098 import extract_process
        result=extract_process(data,name,timeout=app.state.parser_timeout)
        return result["mime"],result["state"],result["text"]
    return extract(data,name)
def install(app,db,repo,sec,authorized):
    def process(key,req,force):
        def op(u):
            sec.document(u,key,force)
            version=parser_version(getattr(app.state,"parser_mode","inline"))
            with db.begin() as c:
                d=repo._doc(c,key)
                rev=d["revision"]
                k=c.execute(select(versions.c.sha256).where(versions.c.document_id==key,versions.c.number==rev)).scalar_one()
                size=c.execute(select(blobs.c.size_bytes).where(blobs.c.sha256==k)).scalar_one()
                q=(cache.c.document_id==key,cache.c.revision==rev,cache.c.parser_version==version)
                prior=c.execute(select(cache).where(*q)).mappings().one_or_none()
                # Type detection depends on name; rename invalidates text cache via source_name.
                if prior is not None and not force and prior["source_name"]==d["name"] and prior["sha256"]==k:
                    return {**dict(prior),"cached":True}
                if size>MAX_BYTES:mime,state,text="application/octet-stream","TOO_LARGE",""
                else:mime,state,text=extract_for_app(app,repo.storage.get(k),d["name"])
                result={"document_id":key,"revision":rev,"parser_version":version,"sha256":k,"source_name":d["name"],"mime":mime,"state":state,"text":text}
                if force:
                    c.execute(delete(cache).where(*q));c.execute(insert(cache).values(**result))
                return {**result,"cached":False}
        try:return authorized(req,"extract_refresh" if force else "extract_preview",key,op)
        except OSError:raise HTTPException(503,"storage unavailable")
    @app.get("/documents/{key}/extraction")
    def preview(key:str,req:Request):return process(key,req,False)
    @app.post("/documents/{key}/extraction")
    def refresh(key:str,req:Request):return process(key,req,True)
