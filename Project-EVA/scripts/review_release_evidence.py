"""Validate evidence package structure and hashes; never authorize release."""
import argparse,datetime,hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/"specifications/RELEASE_CASES_V090.json").read_text())["cases"]
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def nonempty(x):return isinstance(x,str) and bool(x.strip())
def file_ref(root,ref):
    if not isinstance(ref,dict):raise ValueError("artifact must be an object")
    name=ref["path"];sha=ref["sha256"]
    if not nonempty(name) or not isinstance(sha,str) or not re.fullmatch("[a-f0-9]{64}",sha):raise ValueError("invalid artifact reference")
    rel=Path(name)
    if rel.is_absolute() or ".." in rel.parts or ":" in name or "\\" in name or rel.as_posix()!=name:raise ValueError("unsafe artifact path")
    if any((root.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)):raise ValueError("symlink artifact")
    f=root/rel
    if not f.is_file() or f.stat().st_size==0 or digest(f)!=sha:raise ValueError("missing/empty/changed artifact")
def validate(root,manifest,candidate_sha):
    if not isinstance(manifest,dict) or manifest.get("format")!=1 or manifest.get("candidate_manifest_sha256")!=candidate_sha:
        raise ValueError("invalid format or candidate mismatch")
    records=manifest.get("records")
    if not isinstance(records,list):raise ValueError("records must be list")
    known={case:gate for gate,ids in CASES.items() for case in ids}
    seen={};errors=[]
    for i,r in enumerate(records):
        try:
            if not isinstance(r,dict):raise ValueError("record must be object")
            case=r["case_id"]
            if not isinstance(case,str) or case not in known or case in seen:raise ValueError("unknown or duplicate case")
            seen[case]="INVALID"
            if r.get("gate")!=known[case]:raise ValueError("gate mismatch")
            if r.get("result") not in ("PASS","FAIL","BLOCKED"):raise ValueError("invalid result")
            for key in ("operator","environment","procedure","observed"):
                if not nonempty(r.get(key)):raise ValueError("missing "+key)
            dt=datetime.datetime.fromisoformat(r["executed_at"])
            if dt.tzinfo is None:raise ValueError("timestamp must include offset")
            artifacts=r.get("artifacts")
            if not isinstance(artifacts,list) or not artifacts:raise ValueError("artifact required")
            for ref in artifacts:file_ref(root,ref)
            seen[case]=r["result"]
        except (ValueError,TypeError,KeyError,OSError) as e:errors.append({"record":i,"reason":str(e)})
    gates={}
    for gate,ids in CASES.items():
        states=[seen.get(k,"MISSING") for k in ids]
        gates[gate]={"status":"REVIEW_REQUIRED" if all(s=="PASS" for s in states) else "OPEN","cases":dict(zip(ids,states))}
    return {"release":"BLOCKED","structural_valid":not errors,"errors":errors,"gates":gates,"note":"Hash and structure checks do not establish truth or approval."}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("evidence_dir",type=Path);ap.add_argument("--candidate",type=Path,default=ROOT);a=ap.parse_args()
    try:
        r=validate(a.evidence_dir,json.loads((a.evidence_dir/"EVIDENCE.json").read_text()),digest(a.candidate/"FILE_MANIFEST.json"))
        print(json.dumps(r,indent=2));return 0 if r["structural_valid"] else 2
    except (ValueError,TypeError,OSError) as e:print(json.dumps({"release":"BLOCKED","error":str(e)}));return 2
if __name__=="__main__":raise SystemExit(main())
