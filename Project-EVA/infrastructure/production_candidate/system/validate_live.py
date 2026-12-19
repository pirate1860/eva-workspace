"""Actual PG/S3 acceptance harness; only dedicated, disposable, migrated databases."""
import os,hashlib,json,uuid,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import select
from production import config,engine_for,exclusive,schema_gate,storage_for,initialize,application
from server_system import work_once
from security import users
def require(condition):
    if not condition:raise RuntimeError("live smoke assertion failed")
def main():
    from live_gate_v091 import require_live
    require_live()
    if os.getenv("EVA_CONFIRM_DISPOSABLE")!="YES":raise SystemExit("Explicit disposable confirmation required")
    url,endpoint,bucket,prefix=config()
    if not url.database.startswith("eva_test_"):raise SystemExit("Dedicated eva_test_* database required")
    db=engine_for(url)
    try:
        with exclusive(db):
            with db.connect() as c:
                schema_gate(c)
                if c.execute(select(users.c.id)).first():raise RuntimeError("test database already initialized")
            store=storage_for(endpoint,bucket,prefix)
            pw=uuid.uuid4().hex
            _,lib,group,_=initialize(db,store,"acceptance",pw)
            with tempfile.TemporaryDirectory() as td:
                app=application(db,store,Path(td)/"staging")
                with TestClient(app) as c:
                    r=c.post("/auth/login",json={"username":"acceptance","password":pw});r.raise_for_status()
                    h={"Authorization":"Bearer "+r.json()["access_token"]}
                    def req(method,path,body=None):
                        r=c.request(method,path,headers=h,json=body);r.raise_for_status();return r.json()
                    k=req("POST","/documents",{"library_id":lib,"group_id":group,"name":"acceptance.txt","text":"EVA live service acceptance"})["id"]
                    req("POST",f"/documents/{k}/extraction")
                    j=req("POST",f"/system/documents/{k}/index")
                    require(work_once(app)=="SUCCEEDED")
                    require(req("GET",f"/system/jobs/{j['id']}")["state"]=="SUCCEEDED")
                    require(req("POST","/system/search",{"library_id":lib,"query":"body:acceptance"})["results"][0]["id"]==k)
                    f=req("POST",f"/system/libraries/{lib}/fields",{"name":"Verified","kind":"boolean"})["id"]
                    b={"document_ids":[k],"value":True};plan=req("POST",f"/system/fields/{f}/preview",b)
                    require(req("POST",f"/system/fields/{f}/apply",{**b,"digest":plan["digest"]})["changed"]==1)
                    require(req("GET",f"/system/documents/{k}/fields")[f] is True)
                    require(app.state.repo.read(k)==b"EVA live service acceptance")
            print(json.dumps({"status":"PASS","scope":"live unified HTTP/PG/S3/index/metadata smoke","note":"synthetic database and objects retained"}))
    finally:db.dispose()
if __name__=="__main__":main()
