"""Opt-in local extraction process candidate, not a network/filesystem sandbox."""
import sys,subprocess,tempfile,json,os
from pathlib import Path
MAX_BYTES=16*1024*1024
def extract_process(data,name,timeout=12):
    if sys.platform!="linux":raise RuntimeError("Linux resource limits required")
    if len(data)>MAX_BYTES:return {"mime":"application/octet-stream","state":"TOO_LARGE","text":""}
    if not isinstance(name,str) or not name or len(name)>255 or chr(0) in name:raise ValueError("invalid name")
    worker=Path(__file__).resolve().with_name("parser_worker_v098.py")
    with tempfile.TemporaryDirectory(prefix="eva-parser-") as td:
        # No application credentials or other arbitrary environment variables forwarded.
        env={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","PYTHONPATH","LD_LIBRARY_PATH") if k in os.environ}
        env["HOME"]=td;env["TMPDIR"]=td;env["PYTHONDONTWRITEBYTECODE"]="1"
        # Capture bounded worker stdout on disk; RLIMIT_FSIZE limits output.
        with tempfile.TemporaryFile() as output:
            try:r=subprocess.run([sys.executable,"-B",str(worker),name],input=data,stdout=output,stderr=subprocess.DEVNULL,cwd=td,env=env,timeout=timeout)
            except subprocess.TimeoutExpired:return {"mime":"application/octet-stream","state":"FAILED","text":""}
            if r.returncode:return {"mime":"application/octet-stream","state":"FAILED","text":""}
            output.seek(0)
            try:
                result=json.loads(output.read(4*1024*1024+1))
                if set(result)!={"mime","state","text"} or not all(isinstance(v,str) for v in result.values()) or len(result["text"])>500000:raise ValueError()
                if result["state"] not in {"READY","EMPTY","TRUNCATED","FAILED","TOO_LARGE","UNSUPPORTED","ENCRYPTED"}:raise ValueError()
                return result
            except (ValueError,TypeError):return {"mime":"application/octet-stream","state":"FAILED","text":""}
