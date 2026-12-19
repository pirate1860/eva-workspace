import sys,tempfile,time,json,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/production_candidate/system"))
from server_system import init,make_app,work_once
from fastapi.testclient import TestClient
def main():
    out=[]
    with tempfile.TemporaryDirectory(prefix="eva-search-") as td:
        path=Path(td)/"system";u,lib,g,b,d=init(path,"bench","synthetic-benchmark-123")
        with TestClient(make_app(path,automation=True,start_worker=False)) as c:
            h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"bench","password":"synthetic-benchmark-123"}).json()["access_token"]}
            n=0
            for target in (25,100,250):
                t=time.perf_counter()
                while n<target:
                    text=("档案研究 archive topic "+str(n)+" ")*20
                    if n%5==0:text+=" unique-marker"
                    r=c.post("/documents",headers=h,json={"library_id":lib,"group_id":g,"name":f"doc{n}.txt","text":text});r.raise_for_status();n+=1
                while True:
                    state=work_once(c.app)
                    if state is None:break
                    if state!="SUCCEEDED":raise RuntimeError(state)
                setup=time.perf_counter()-t
                times=[]
                for _ in range(5):
                    t=time.perf_counter();r=c.post("/system/search",headers=h,json={"library_id":lib,"query":"body:unique-marker","limit":100});r.raise_for_status();times.append(time.perf_counter()-t)
                    if r.json()["total"]!=target//5:raise RuntimeError(r.text)
                out.append({"synthetic_documents":target,"matches":target//5,"incremental_setup_seconds":setup,"median_query_ms":statistics.median(times)*1000,"samples":5})
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
