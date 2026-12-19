from contextlib import closing
"""Offline maintenance. Stop EVA before using any command in this module."""
from pathlib import Path
import sqlite3, hashlib, json, shutil, tempfile, os, argparse
from datetime import datetime, timezone
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def dbopen(path):
    return sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)
def inventory(path):
    path=Path(path); issues=[]; warnings=[]
    if any(f.is_symlink() for f in path.rglob("*")): raise ValueError("symlinks not supported")
    with closing(dbopen(path/"eva.sqlite")) as c:
        if c.execute("PRAGMA user_version").fetchone()[0] not in (0,1,2,3,4,5,6): issues.append("unknown schema version")
        if c.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]: issues.append("database integrity failure")
        if c.execute("PRAGMA foreign_key_check").fetchall(): issues.append("foreign key violations")
        for k,size in c.execute("SELECT sha256,size_bytes FROM storage_objects"):
            if len(k)!=64 or any(x not in "0123456789abcdef" for x in k):
                issues.append("invalid object key");continue
            f=path/"objects"/"objects"/"sha256"/k[:2]/k[2:4]/k
            if not f.is_file(): issues.append("missing object "+k)
            elif f.stat().st_size!=size or digest(f)!=k: issues.append("corrupt object "+k)
        for k, in c.execute("""SELECT d.id FROM documents d WHERE
            NOT EXISTS(SELECT 1 FROM document_versions v WHERE v.document_id=d.id AND v.number=d.revision)
            OR (d.trashed=1 AND EXISTS(SELECT 1 FROM placements p WHERE p.document_id=d.id))
            OR (d.trashed=0 AND NOT EXISTS(SELECT 1 FROM placements p WHERE p.document_id=d.id))"""):
            issues.append("invalid document state "+k)
        for sid,n,size,k in c.execute("""SELECT p.session_id,p.number,p.size,p.sha256 FROM upload_parts p JOIN upload_sessions s ON s.id=p.session_id WHERE s.state='OPEN'"""):
            if not safe_id(sid) or n<0: issues.append("invalid part path");continue
            f=path/"staging"/sid/str(n)
            if not f.is_file() or f.stat().st_size!=size or digest(f)!=k: issues.append("missing/corrupt open part "+sid+"/"+str(n))
        if c.execute("SELECT 1 FROM sqlite_master WHERE name='group_parents'").fetchone():
            edges=dict(c.execute("SELECT group_id,parent_id FROM group_parents"))
            for key in edges:
                seen=set();cur=key
                while cur in edges:
                    if cur in seen:issues.append("group cycle "+key);break
                    seen.add(cur);cur=edges[cur]
        registered={r[0] for r in c.execute("SELECT sha256 FROM storage_objects")}
        for f in (path/"objects"/"objects"/"sha256").glob("*/*/*"):
            if f.is_file() and f.name not in registered: warnings.append("unregistered object "+f.name)
    return {"ok":not issues,"issues":issues,"warnings":warnings}
def safe_id(s):
    return len(s)==36 and all(x in "0123456789abcdef-" for x in s)
def files(path):
    result={}
    for f in sorted(path.rglob("*")):
        if f.is_symlink(): raise ValueError("symlinks not supported")
        if f.is_file(): result[f.relative_to(path).as_posix()] = digest(f)
    return result
def ensure_separate(a,b):
    a,b=Path(a).resolve(),Path(b).resolve()
    if a==b or a in b.parents or b in a.parents: raise ValueError("paths must be separate")
    if b.exists(): raise FileExistsError(b)
    return a,b
def backup(source,destination):
    source,destination=ensure_separate(source,destination)
    report=inventory(source)
    if not report["ok"]: raise ValueError(str(report))
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as td:
        tmp=Path(td)/"snapshot"; tmp.mkdir()
        for name in ("objects","staging"):
            if (source/name).exists():
                files(source/name)
                shutil.copytree(source/name,tmp/name)
        with closing(dbopen(source/"eva.sqlite")) as a, closing(sqlite3.connect(tmp/"eva.sqlite")) as b, b:
            a.backup(b)
        check=inventory(tmp)
        if not check["ok"]: raise ValueError(str(check))
        manifest={"format":1,"created":datetime.now(timezone.utc).isoformat(),"files":files(tmp)}
        (tmp/"BACKUP_MANIFEST.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
        if destination.exists(): raise FileExistsError(destination)
        tmp.rename(destination)
    return report
def verify(snapshot):
    snapshot=Path(snapshot)
    manifest=json.loads((snapshot/"BACKUP_MANIFEST.json").read_text(encoding="utf-8"))
    if manifest["format"]!=1: raise ValueError("unknown backup format")
    actual=files(snapshot);actual.pop("BACKUP_MANIFEST.json")
    if actual!=manifest["files"]: raise ValueError("backup checksum or file set mismatch")
    report=inventory(snapshot)
    if not report["ok"]: raise ValueError(str(report))
    return report
def restore(snapshot,destination):
    snapshot,destination=ensure_separate(snapshot,destination)
    verify(snapshot)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as td:
        tmp=Path(td)/"restored"
        shutil.copytree(snapshot,tmp,ignore=shutil.ignore_patterns("BACKUP_MANIFEST.json"))
        expected=json.loads((snapshot/"BACKUP_MANIFEST.json").read_text())["files"]
        if files(tmp)!=expected: raise ValueError("copy checksum mismatch")
        # Never restore active bearer sessions.
        with closing(sqlite3.connect(tmp/"eva.sqlite")) as c, c: c.execute("UPDATE auth_sessions SET revoked=1")
        report=inventory(tmp)
        if not report["ok"]: raise ValueError(str(report))
        if destination.exists(): raise FileExistsError(destination)
        tmp.rename(destination)
    return report
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command",choices=["check","backup","verify","restore"])
    ap.add_argument("source",type=Path);ap.add_argument("destination",type=Path,nargs="?")
    ap.add_argument("--offline",action="store_true",help="confirm all writers have stopped")
    a=ap.parse_args()
    if not a.offline: ap.error("stop all EVA instances and confirm --offline")
    if a.command in ("backup","restore") and a.destination is None: ap.error("destination required")
    result={"check":inventory,"verify":verify,"backup":backup,"restore":restore}[a.command](*([a.source,a.destination] if a.command in ("backup","restore") else [a.source]))
    print(json.dumps(result,indent=2))
    if not result["ok"]: raise SystemExit(1)
if __name__=="__main__":main()
