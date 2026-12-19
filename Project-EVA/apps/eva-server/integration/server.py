"""Loopback-only integration candidate. Not a production deployment."""
from pathlib import Path
import sys, os, argparse, getpass, threading
BASE=Path(__file__).resolve().parents[3]
LAB=BASE/"experiments/eva-lab"
sys.path[:0]=[str(LAB/x) for x in ("security","transfer","persistence")]
from sqlalchemy import create_engine,select,update,insert,inspect
from repository import Repository,configure,uid
from schema import docs,placements,groups,versions,libraries,metadata
from storage import LocalStorage
from engine import Transfer
from security import Security,users,grants,Unauthorized,Denied
from secure_api import create_app
from fastapi import Request,HTTPException
from fastapi.responses import HTMLResponse,JSONResponse
from starlette.concurrency import run_in_threadpool
from contextlib import asynccontextmanager
import time, secrets, re
from schema_version import gate,stamp,adopt,upgrade
from organization import install
from processing import install as install_processing
from search_engine import install as install_search
from smart_groups import install as install_smart_groups
from smart_rules import install as install_rules
from intelligence import install as install_intelligence
from pdf_engine import install as install_pdf
def components(path):
    path=Path(path).resolve(); path.mkdir(parents=True,exist_ok=True)
    gate(path,metadata)
    db=create_engine("sqlite:///"+str(path/"eva.sqlite"))
    configure(db)
    repo=Repository(db,LocalStorage(path/"objects"))
    transfer=Transfer(repo,path/"staging",max_size=32*1024*1024)
    sec=Security(db)
    stamp(path,metadata)
    return db,repo,transfer,sec
def initialize(path,username,password):
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}",username) or not 12<=len(password)<=256:
        raise ValueError("invalid credentials")
    db,repo,transfer,sec=components(path)
    try:
        salt=secrets.token_bytes(16)
        password_hash=sec.password_hash(password,salt)
        user,lib,a,b,cid=[uid() for _ in range(5)]
        data="Project EVA\\n\\n这是本地集成实验。请使用非敏感样本。".encode()
        with db.begin() as c:
            if c.execute(select(users.c.id)).first(): raise ValueError("already initialized")
            c.execute(insert(users).values(id=user,username=username,salt=salt,password_hash=password_hash,active=True))
            c.execute(insert(libraries).values(id=lib,name="EVA 示例知识库"))
            c.execute(insert(grants).values(user_id=user,library_id=lib,role="owner"))
            for key,name in [(a,"收件箱"),(b,"项目资料"),(cid,"参考文献")]:
                c.execute(insert(groups).values(id=key,library_id=lib,name=name))
            key=repo.storage.put(data)
            doc=repo._create(c,lib,b,"欢迎使用 EVA.md",key,len(data))
        return user,lib,a,b,doc
    finally: db.dispose()
def build(path, supplied_components=None, text_source=None, actor_scope=None):
    db,repo,transfer,sec=supplied_components if supplied_components is not None else components(path)
    app=create_app(sec,repo,transfer,actor_scope)
    app.title="EVA Integration Lab"; app.version="0.2.0"
    app.state.db=db; app.state.sec=sec
    @asynccontextmanager
    async def lifespan(app):
        yield
        db.dispose()
    app.router.lifespan_context=lifespan
    # Process-wide login throttling; bounded memory; intentionally simple local lab policy.
    attempts=[]; guard=threading.Lock()
    @app.middleware("http")
    async def boundary(req,call_next):
        host=req.headers.get("host","")
        if host not in ("127.0.0.1","localhost","testserver") and not (host.startswith(("127.0.0.1:","localhost:")) and host.rsplit(":",1)[1].isdigit()):
            return JSONResponse({"detail":"invalid host"},400)
        origin=req.headers.get("origin")
        if origin and origin not in ("http://"+host,"https://"+host):
            return JSONResponse({"detail":"invalid origin"},403)
        if req.url.path=="/auth/login" and req.method=="POST":
            with guard:
                now=time.monotonic(); attempts[:]=[x for x in attempts if now-x<60]
                if len(attempts)>=10: return JSONResponse({"detail":"try later"},429,headers={"Retry-After":"60"})
                attempts.append(now)
        # Limit JSON bodies; chunk endpoint has its own bounded reader.
        if req.method in ("POST","PUT","PATCH") and "/parts/" not in req.url.path:
            length=req.headers.get("content-length")
            if length is not None:
                try:
                    if not 0<=int(length)<=5*1024*1024: return JSONResponse({"detail":"body too large"},413)
                except ValueError: return JSONResponse({"detail":"invalid length"},400)
            elif req.headers.get("transfer-encoding"):
                return JSONResponse({"detail":"length required"},411)
        response=await call_next(req)
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["X-Frame-Options"]="DENY"
        response.headers["Content-Security-Policy"]="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data: blob:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        return response
    def authorized(req,action,target,fn):
        with sec.lock:
            token=req.headers.get("authorization","")
            try: u=sec.authenticate(token[7:] if token.startswith("Bearer ") else "")
            except Unauthorized:
                sec.record(None,action,target,"unauthorized")
                raise HTTPException(401,"authentication required")
            try:
                if actor_scope:
                    with actor_scope(u):result=fn(u)
                else:result=fn(u)
            except (Denied,KeyError):
                sec.record(u,action,target,"denied")
                raise HTTPException(404,"resource not found")
            except Exception:
                sec.record(u,action,target,"error")
                raise
            sec.record(u,action,target,"ok")
            return result
    @app.get("/",response_class=HTMLResponse,include_in_schema=False)
    def index():
        return (Path(__file__).parent/"workspace.html").read_text(encoding="utf-8")
    @app.get("/health")
    def health(): return {"status":"ok","mode":"local-experiment"}
    @app.get("/libraries/{lib}/trash")
    def trash(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c: return [dict(r) for r in c.execute(select(docs).where(docs.c.library_id==lib,docs.c.trashed==True)).mappings()]
        return authorized(req,"list_trash",lib,op)
    @app.get("/documents/{key}/details")
    def details(key:str,req:Request):
        def op(u):
            sec.document(u,key)
            with db.connect() as c:
                d=repo.info(key)
                places=[dict(r) for r in c.execute(select(groups.c.id,groups.c.name).join(placements,placements.c.group_id==groups.c.id).where(placements.c.document_id==key)).mappings()]
                history=[dict(r) for r in c.execute(select(versions.c.number,versions.c.sha256).where(versions.c.document_id==key).order_by(versions.c.number.desc())).mappings()]
            return {"document":d,"placements":places,"versions":history}
        return authorized(req,"document_details",key,op)
    install(app,db,repo,sec,authorized)
    install_processing(app,db,repo,sec,authorized)
    install_search(app,db,repo,sec,authorized,text_source)
    install_smart_groups(app,db,repo,sec,authorized,text_source)
    install_rules(app,db,repo,sec,authorized,text_source)
    install_intelligence(app,db,repo,sec,authorized,text_source)
    install_pdf(app,db,repo,sec,authorized)
    app.openapi_schema=None
    return app
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["init","serve","adopt","upgrade"])
    parser.add_argument("--data",default=str(BASE/"local-data"))
    parser.add_argument("--username",default="owner")
    parser.add_argument("--port",type=int,default=8765)
    args=parser.parse_args()
    if args.command=="upgrade":
        if input("Confirm offline verified backup (type UPGRADE): ")!="UPGRADE":raise SystemExit("Cancelled")
        upgrade(args.data,metadata)
        print("Schema upgraded to 6.")
    elif args.command=="adopt":
        if input("Confirm offline, backed up legacy database (type ADOPT): ")!="ADOPT": raise SystemExit("Cancelled")
        adopt(args.data,metadata)
        print("Legacy schema baseline recorded.")
    elif args.command=="init":
        password=getpass.getpass("New password (12+ characters): ")
        if password!=getpass.getpass("Confirm password: "): raise SystemExit("Passwords do not match")
        initialize(args.data,args.username,password)
        print("Initialized local sample library.")
    else:
        import uvicorn
        app=build(args.data)
        with app.state.db.connect() as c:
            if not c.execute(select(users.c.id)).first(): raise SystemExit("Run init first.")
        uvicorn.run(app,host="127.0.0.1",port=args.port,workers=1,proxy_headers=False)
if __name__=="__main__": main()
