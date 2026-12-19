"""Exercise the unified local API with disposable synthetic data."""
import sys,tempfile,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/production_candidate/system"))
from server_system import init,make_app,work_once
from fastapi.testclient import TestClient
def main():
    with tempfile.TemporaryDirectory(prefix="eva-smoke-") as td:
        import secrets
        path=Path(td)/"system";pw=secrets.token_hex(24)
        _,lib,g,_,_=init(path,"smoke",pw)
        with TestClient(make_app(path,automation=True,start_worker=False)) as c:
            login=c.post("/auth/login",json={"username":"smoke","password":pw});login.raise_for_status()
            h={"Authorization":"Bearer "+login.json()["access_token"]}
            r=c.post("/documents",headers=h,json={"library_id":lib,"group_id":g,"name":"smoke.md","text":"EVA smoke verification"})
            r.raise_for_status();key=r.json()["id"]
            # Explicit checks remain active with python -O.
            for i in range(10):
                state=work_once(c.app)
                if state is None:break
                if state!="SUCCEEDED":raise RuntimeError("worker failed")
            else:raise RuntimeError("queue not drained")
            r=c.post("/system/search",headers=h,json={"library_id":lib,"query":"body:verification"})
            r.raise_for_status()
            if key not in [x["id"] for x in r.json()["results"]]:raise RuntimeError("search failed")
            r=c.get("/workspace");r.raise_for_status()
            if "CORE EDITION" not in r.text:raise RuntimeError("workspace route missing")
    print(json.dumps({"status":"PASS","scope":"isolated local ASGI smoke; not live network or browser"}))
if __name__=="__main__":main()
