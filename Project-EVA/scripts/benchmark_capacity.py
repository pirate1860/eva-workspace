"""Synthetic local ASGI capacity benchmark. No external network or user data."""
import sys,tempfile,time,json,hashlib,uuid,platform,zipfile,resource
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/production_candidate/system"))
from server_system import init,make_app
from fastapi.testclient import TestClient
from sqlalchemy import select,func
from schema import blobs
from system_integrity import check
M=1024*1024
def require(condition,message):
    if not condition:raise RuntimeError(message)
def main():
    result={"scope":"local ASGI SQLite CAS; single run; no network","platform":platform.platform(),"python":platform.python_version(),"measurements":{}}
    m=result["measurements"]
    with tempfile.TemporaryDirectory(prefix="eva-capacity-") as td:
        path=Path(td)/"system";u,lib,g,b,d=init(path,"bench","synthetic-benchmark-123")
        with TestClient(make_app(path)) as c:
            h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"bench","password":"synthetic-benchmark-123"}).json()["access_token"]}
            def call(method,url,body=None,code=200):
                r=c.request(method,url,json=body,headers=h);require(r.status_code==code,f"{url}: {r.status_code} expected {code}");return r.json()
            part=b"EVA benchmark payload\n";part=(part*(M//len(part)+1))[:M]
            sha=hashlib.sha256(part*32).hexdigest();ph=hashlib.sha256(part).hexdigest()
            def start(name,size=32*M):
                return call("POST","/uploads",{"library_id":lib,"group_id":g,"name":name,"size":size,"sha256":sha,"part_size":M},201)["id"]
            def send(sid,n):
                r=c.put(f"/uploads/{sid}/parts/{n}",headers={**h,"X-Content-SHA256":ph},content=part);require(r.status_code==200,"part rejected")
            t=time.perf_counter();files=[]
            for i in range(4):
                name=f"file{i}.bin";sid=start(name)
                for n in range(32):
                    if i==0 and n==17:continue
                    send(sid,n)
                files.append({"session_id":sid,"path":["benchmark",name]})
            m["stage_127_mib_seconds"]=time.perf_counter()-t
            batch={"group_id":g,"request_id":uuid.uuid4().hex,"files":files}
            url=f"/system/libraries/{lib}/staged-import"
            call("POST",url,batch,409)
            # Reopen app is not required to recover from missing part; check persisted status.
            send(files[0]["session_id"],17)
            t=time.perf_counter();receipt=call("POST",url,batch);m["commit_128_mib_seconds"]=time.perf_counter()-t
            require(receipt["bytes"]==128*M,"wrong total")
            t=time.perf_counter();require(call("POST",url,batch)==receipt,"replay changed");m["replay_seconds"]=time.perf_counter()-t
            m["missing_part_recovery"]=True
            m["batch_bytes"]=receipt["bytes"]
            # Initial welcome file would exceed export cap; remove its only placement.
            call("DELETE",f"/documents/{d}/placements/{b}")
            t=time.perf_counter()
            archive=Path(td)/"export.zip"
            with c.stream("GET",f"/system/libraries/{lib}/stream-export",headers=h) as response:
                require(response.status_code==200,"export failed")
                with archive.open("wb") as f:
                    for chunk in response.iter_bytes():f.write(chunk)
            m["export_seconds"]=time.perf_counter()-t;m["archive_bytes"]=archive.stat().st_size
            with zipfile.ZipFile(archive) as z:
                manifest=json.loads(z.read("MANIFEST.json"));require(len(manifest["placements"])==4,"wrong count")
                for item in manifest["placements"]:
                    digest=hashlib.sha256()
                    with z.open(item["archive_path"]) as f:
                        for chunk in iter(lambda:f.read(M),b""):digest.update(chunk)
                    require(digest.hexdigest()==sha==item["sha256"],"export corruption")
            with c.app.state.db.connect() as db:
                m["large_physical_objects"]=db.execute(select(func.count()).select_from(blobs).where(blobs.c.sha256==sha)).scalar_one()
            require(m["large_physical_objects"]==1,"dedup failed")
            m["export_verified"]=True
        require(check(path)["ok"],"integrity failed")
        m["integrity_after_transfer"]=True
    result["peak_rss_kib_linux"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
