"""Read-only dependency closure audit for the local profile; never certifies release."""
import json,platform,sys
from pathlib import Path
from importlib import metadata
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
ROOT=Path(__file__).resolve().parents[1]
def audit():
    path=ROOT/"experiments/eva-lab/persistence/requirements-lab.txt"
    requirements=[Requirement(s.strip()) for s in path.read_text().splitlines() if s.strip() and not s.strip().startswith("#")]
    requirements.append(Requirement("alembic==1.18.4"))
    seen={};missing=[];mismatch=[]
    def visit(req):
        if req.marker and not req.marker.evaluate({"extra":""}):return
        key=canonicalize_name(req.name)
        try:d=metadata.distribution(req.name)
        except metadata.PackageNotFoundError:missing.append(str(req));return
        if req.specifier and not req.specifier.contains(d.version,prereleases=True):
            mismatch.append({"requirement":str(req),"installed":d.version})
        if key in seen:return
        seen[key]=d.version
        for item in d.requires or []:visit(Requirement(item))
    for req in requirements:visit(req)
    return {"python":platform.python_version(),"platform":platform.system(),"architecture":platform.machine(),"direct_count":len(requirements),"installed_closure":seen,"missing":missing,"mismatch":mismatch,"local_metadata_status":"PASS" if not missing and not mismatch else "BLOCKED","release":"BLOCKED","limitations":"Metadata only; default extras only; no wheel hashes, import validation, platform portability or vulnerability assessment."}
if __name__=="__main__":
    report=audit();print(json.dumps(report,indent=2));raise SystemExit(0 if report["local_metadata_status"]=="PASS" else 2)
