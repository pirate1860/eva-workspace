"""Serve built candidate with existing local Core API, only on loopback."""
import argparse,sys
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi import HTTPException
import uvicorn
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"eva-server/integration"))
from server import build
def candidate(data,dist=None):
    dist=Path(dist or HERE/"dist").resolve()
    if not (dist/"index.html").is_file() or not (dist/"assets").is_dir():
        raise RuntimeError("React build missing; install dependencies and run npm run build first")
    app=build(data)
    @app.get("/workspace",include_in_schema=False)
    def workspace():return FileResponse(dist/"index.html",media_type="text/html")
    app.mount("/assets",StaticFiles(directory=dist/"assets"),name="workspace-assets")
    @app.middleware("http")
    async def workspace_csp(req,call_next):
        res=await call_next(req)
        if req.url.path=="/workspace" or req.url.path.startswith("/assets/"):
            res.headers["Content-Security-Policy"]="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' blob: data:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        return res
    return app
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--data",required=True);parser.add_argument("--port",type=int,default=8765)
    a=parser.parse_args();uvicorn.run(candidate(a.data),host="127.0.0.1",port=a.port,workers=1)
