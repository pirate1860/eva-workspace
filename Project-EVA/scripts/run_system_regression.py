"""Run the complete known business suite, not browser or live-service tests."""
import subprocess,sys,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
I=ROOT/"infrastructure/production_candidate"; A=ROOT/"apps/eva-server/integration"; U=ROOT/"apps/eva-workspace/react_candidate"
def main():
    tasks=[(I/"system",[f.stem for f in sorted((I/"system").glob("test_*.py"))]),(I,["test_infrastructure"])]
    tasks += [(I/d,[n]) for d,n in [("jobs","test_jobs"),("search","test_index"),("ocr","test_ocr"),("external","test_external"),("documents","test_advanced")]]
    tasks += [(A,["test_core_workflow","test_core_migrations","test_pdf_engine","test_intelligence","test_smart_rules","test_smart_groups","test_search","test_processing","test_foundation","test_integration","test_organization"])]
    tasks += [(ROOT/"experiments/eva-lab"/d,[]) for d in ("object_model","persistence","transfer","security")]
    count=0
    for path,args in tasks:
        r=subprocess.run([sys.executable,"-B","-m","unittest","-v",*args],cwd=path,capture_output=True,text=True)
        print(r.stderr,flush=True)
        if r.returncode or "skipped=" in r.stderr:return 1
        count+=int(re.search(r"Ran (\d+) tests?",r.stderr).group(1))
    r=subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","tests","-v"],cwd=U,capture_output=True,text=True)
    print(r.stderr)
    if r.returncode:return 1
    count+=int(re.search(r"Ran (\d+) tests?",r.stderr).group(1))
    subprocess.run(["tsc","-p","tsconfig.state.json"],cwd=U,check=True)
    r=subprocess.run(["node","--test","tests/state.test.mjs"],cwd=U,capture_output=True,text=True)
    print(r.stdout)
    if r.returncode:return 1
    n=int(re.search(r"# pass (\d+)",r.stdout).group(1))
    r=subprocess.run(["node","--test","test_workspace_events.mjs"],cwd=I/"system",capture_output=True,text=True)
    print(r.stdout)
    if r.returncode:return 1
    n+=int(re.search(r"# pass (\d+)",r.stdout).group(1))
    print(json.dumps({"python":count,"node":n,"business_total":count+n,"scope":"local business only"}))
    return 0 if count==454 and n==47 else 2
if __name__=="__main__":raise SystemExit(main())
