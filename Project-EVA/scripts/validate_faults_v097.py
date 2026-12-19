"""Disposable local ASGI fault checks; no network or production data."""
import sys,tempfile,json,hashlib,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"infrastructure/production_candidate/system"))
from server_system import init,make_app
from fastapi.testclient import TestClient
from system_integrity import check
from system_backup import save,recover
from sqlalchemy import select
from engine import sessions
from schema import blobs
M=1024*1024
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def main():
    out={}
    with tempfile.TemporaryDirectory(prefix="eva-fault-") as td:
        base=Path(td);path=base/"system"
        u,lib,g,b,d=init(path,"fault","synthetic-fault-password")
        with TestClient(make_app(path)) as c:
            r=c.post("/auth/login",json={"username":"fault","password":"synthetic-fault-password"});r.raise_for_status()
            h={"Authorization":"Bearer "+r.json()["access_token"]}
            def req(method,url,body=None,code=200):
                r=c.request(method,url,json=body,headers=h)
                require(r.status_code==code,f"{url}: expected {code}, got {r.status_code}")
                return r.json()
            sha=hashlib.sha256(b"synthetic").hexdigest()
            def start(name,size,code):
                return req("POST","/uploads",{"library_id":lib,"group_id":g,"name":name,"size":size,"sha256":sha,"part_size":M},code)
            start("oversize.bin",32*M+1,400)
            out["oversize_single_rejected"]=True
            files=[]
            for i in range(5):
                name=f"large{i}.bin";sid=start(name,32*M,201)["id"]
                files.append({"session_id":sid,"path":[name]})
            before=req("GET",f"/libraries/{lib}/tree")
            req("POST",f"/system/libraries/{lib}/staged-import",{"group_id":g,"request_id":uuid.uuid4().hex,"files":files},400)
            require(req("GET",f"/libraries/{lib}/tree")==before,"group state changed")
            with c.app.state.db.connect() as db:
                require(set(db.execute(select(sessions.c.state)).scalars())=={"OPEN"},"session mutated")
            out["oversize_batch_rejected_before_reading_parts"]=True
            out["oversize_sessions_unchanged"]=True
            key=req("POST","/documents",{"library_id":lib,"group_id":g,"name":"fault.txt","text":"fault injection content"},201)["id"]
            require(c.get(f"/documents/{key}/content",headers=h).content==b"fault injection content","initial content")
            digest=hashlib.sha256(b"fault injection content").hexdigest()
        snap=base/"backup";save(path,snap)
        matches=[f for f in path.rglob(digest) if f.is_file()]
        require(len(matches)==1,"object file missing or ambiguous")
        matches[0].write_bytes(b"corrupted")
        require(not check(path)["ok"],"corruption missed")
        out["object_corruption_detected"]=True
        try:save(path,base/"bad-backup")
        except ValueError:pass
        else:raise RuntimeError("corrupt source backed up")
        require(not (base/"bad-backup").exists(),"bad backup published")
        out["corrupt_backup_refused"]=True
        dest=base/"restored";recover(snap,dest)
        require(check(dest)["ok"],"restored integrity")
        with TestClient(make_app(dest)) as c:
            require(c.get("/libraries",headers=h).status_code==401,"old token still valid")
            r=c.post("/auth/login",json={"username":"fault","password":"synthetic-fault-password"});r.raise_for_status()
            nh={"Authorization":"Bearer "+r.json()["access_token"]}
            require(c.get(f"/documents/{key}/content",headers=nh).content==b"fault injection content","restored content")
        out["clean_restore_verified"]=True
        out["old_session_revoked"]=True
        damaged=base/"damaged-snapshot"
        import shutil
        shutil.copytree(snap,damaged)
        manifest=damaged/"SYSTEM_MANIFEST.json";manifest.write_text("{}")
        try:recover(damaged,base/"bad-restore")
        except ValueError:pass
        else:raise RuntimeError("damaged snapshot accepted")
        require(not (base/"bad-restore").exists(),"bad restore published")
        out["damaged_snapshot_rejected"]=True
    print(json.dumps({"scope":"local ASGI and offline SQLite/CAS fault checks","checks":out},indent=2))
if __name__=="__main__":main()
