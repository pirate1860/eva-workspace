"""Read-only local environment and package checks. Never grants production approval."""
import argparse,hashlib,json,platform,shutil,sys,os
from pathlib import Path
from importlib import metadata
ROOT=Path(__file__).resolve().parents[1]
GATES=("postgres_live","s3_live","restore_fault","react_build","browser_workflow","windows_x86_64","kylin_arm64","large_transfer","parser_isolation","original_parity","scope_review")
PACKAGES=("fastapi","sqlalchemy","pydantic","boto3","httpx","uvicorn","pypdf","defusedxml","pypdfium2","Pillow","alembic")
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    return h.hexdigest()
def verify_package(root):
    manifest=root/"FILE_MANIFEST.json"
    try:
        expected=json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(expected,dict) or not expected: return False
        for name,sha in expected.items():
            if not isinstance(name,str) or not isinstance(sha,str) or len(sha)!=64:return False
            rel=Path(name)
            if rel.is_absolute() or ".." in rel.parts or "\\" in name or ":" in name or rel.as_posix()!=name:return False
            f=root/rel
            if any((root.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)) or not f.is_file() or digest(f)!=sha:return False
        return True
    except (OSError,ValueError,TypeError):return False
def inspect_environment(root=ROOT,env=None):
    env=os.environ if env is None else env
    versions={}
    for name in (*PACKAGES,"psycopg"):
        try:versions[name]=metadata.version(name)
        except metadata.PackageNotFoundError:versions[name]=None
    ui=root/"apps/eva-workspace/react_candidate"
    return {"python":platform.python_version(),"platform":platform.system(),"arch":platform.machine(),
            "packages":versions,"commands":{x:bool(shutil.which(x)) for x in ("node","npm","tsc","tesseract","postgres","psql","docker","minio","rea","craft-anything")},
            "configuration_present":{x:bool(env.get(x)) for x in ("EVA_PG_URL","EVA_S3_ENDPOINT","EVA_S3_BUCKET","EVA_S3_PREFIX")},
            "react_artifacts":{"lockfile":(ui/"package-lock.json").is_file(),"index":(ui/"dist/index.html").is_file(),"assets":(ui/"dist/assets").is_dir()},
            "manifest_matches":verify_package(root)}
def report(root=ROOT,env=None):
    info=inspect_environment(root,env)
    missing=[k for k in PACKAGES if not info["packages"][k]]
    local=not missing and info["manifest_matches"] and sys.version_info>=(3,11)
    return {"format":1,"environment":info,"local_candidate":{"status":"READY_FOR_SMOKE" if local else "BLOCKED","missing_packages":missing},
            "release":{"status":"BLOCKED","gates":{k:"UNVERIFIED" for k in GATES},
            "reason":"External acceptance and reviewed evidence required; this preflight cannot certify production."}}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--profile",choices=["local","release"],default="local")
    a=ap.parse_args();r=report();print(json.dumps(r,indent=2))
    return 0 if a.profile=="local" and r["local_candidate"]["status"]=="READY_FOR_SMOKE" else 2
if __name__=="__main__":raise SystemExit(main())
