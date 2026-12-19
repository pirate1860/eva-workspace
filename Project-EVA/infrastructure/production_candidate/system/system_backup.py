"""Offline local system backup. External originals are not included."""
import json,shutil,tempfile,sqlite3
from pathlib import Path
from contextlib import closing
from server_system import check_schema,MARKER
from maintenance import backup,restore,verify,files,ensure_separate,inventory
def save(src,dst):
    src,dst=ensure_separate(src,dst);check_schema(src)
    from system_integrity import check
    if not check(src)["ok"]:raise ValueError("system integrity failure before backup")
    dst.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as td:
        tmp=Path(td)/"system";tmp.mkdir()
        backup(src,tmp/"core")
        shutil.copyfile(src/MARKER,tmp/MARKER)
        (tmp/"SYSTEM_MANIFEST.json").write_text(json.dumps(files(tmp),indent=2))
        if dst.exists():raise FileExistsError(dst)
        tmp.rename(dst)
def recover(src,dst):
    src,dst=ensure_separate(src,dst)
    expected=json.loads((src/"SYSTEM_MANIFEST.json").read_text())
    actual=files(src);actual.pop("SYSTEM_MANIFEST.json")
    if actual!=expected:raise ValueError("system backup checksum mismatch")
    verify(src/"core");dst.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as td:
        tmp=Path(td)/"restored"
        restore(src/"core",tmp)
        shutil.copyfile(src/MARKER,tmp/MARKER)
        check_schema(tmp)
        # All live leases invalidated, all unfinished jobs require explicit requeue design.
        # Preserve history and terminal results; never replay work after restore automatically.
        import uuid,time
        with closing(sqlite3.connect(tmp/"eva.sqlite")) as c,c:
            for k,attempt in c.execute("SELECT id,attempt FROM persistent_jobs WHERE state IN ('PENDING','RUNNING','RETRY_WAIT')").fetchall():
                c.execute("UPDATE persistent_jobs SET state='CANCELLED',lease_until=NULL,lease_token=NULL,worker=NULL,error_code='restored_cancelled' WHERE id=?",(k,))
                c.execute("INSERT INTO persistent_job_events(id,job_id,at,state,attempt,code) VALUES(?,?,?,?,?,?)",(str(uuid.uuid4()),k,int(time.time()*1000),"CANCELLED",attempt,"restored_cancelled"))
            for rid,result in c.execute("SELECT id,result FROM rule_runs").fetchall():
                if result is None or json.loads(result).get("approval_state")=="PENDING":
                    c.execute("UPDATE rule_runs SET result=? WHERE id=?",(json.dumps({"approval_state":"RESTORED_REVOKED"}),rid))
            for sid,attempt in c.execute("SELECT id,attempt FROM persistent_jobs j WHERE kind='event_subscription' AND state='SUCCEEDED' AND NOT EXISTS(SELECT 1 FROM persistent_jobs child WHERE child.dedup_key='event:'||j.id)").fetchall():
                c.execute("UPDATE persistent_jobs SET state='CANCELLED',result=NULL,error_code='restored_cancelled' WHERE id=?",(sid,))
                c.execute("INSERT INTO persistent_job_events(id,job_id,at,state,attempt,code) VALUES(?,?,?,?,?,?)",(str(uuid.uuid4()),sid,int(time.time()*1000),"CANCELLED",attempt,"restored_cancelled"))
            c.execute("UPDATE external_files SET state='OFFLINE'")
        from system_integrity import check
        if not check(tmp)["ok"]:raise ValueError("restored integrity failure")
        if dst.exists():raise FileExistsError(dst)
        tmp.rename(dst)
if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument("command",choices=["backup","restore"]);ap.add_argument("source");ap.add_argument("destination");ap.add_argument("--offline",action="store_true")
    a=ap.parse_args()
    if not a.offline:ap.error("stop all writers; confirm --offline")
    (save if a.command=="backup" else recover)(a.source,a.destination)
