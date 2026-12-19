"""Optional React host over the unified system. Requires an independently built dist."""
import argparse,sys
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"infrastructure/production_candidate/system"))
from server_system import make_app
def candidate(data,dist=None):
    dist=Path(dist or HERE/"dist").resolve()
    if not (dist/"index.html").is_file() or not (dist/"assets").is_dir():
        raise RuntimeError("React dist missing")
    app=make_app(data)
    @app.get("/react-workspace",include_in_schema=False)
    def workspace():return FileResponse(dist/"index.html",media_type="text/html")
    app.mount("/assets",StaticFiles(directory=dist/"assets"),name="react-assets")
    @app.middleware("http")
    async def react_headers(req,call_next):
        res=await call_next(req)
        if req.url.path=="/react-workspace" or req.url.path.startswith("/assets/"):
            res.headers["Content-Security-Policy"]="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' blob: data:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
            res.headers["Cache-Control"]="no-store"
        return res
    return app
if __name__=="__main__":
    import uvicorn
    ap=argparse.ArgumentParser();ap.add_argument("--data",required=True);ap.add_argument("--port",type=int,default=8765)
    a=ap.parse_args();uvicorn.run(candidate(a.data),host="127.0.0.1",port=a.port,workers=1,proxy_headers=False)
