"""Disposable Linux child resource probe; not a sandbox certification."""
import sys,json,resource,tempfile,signal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"apps/eva-server/integration"))
from parser_worker_v098 import apply_limits
def main():
    apply_limits()
    out={k:list(resource.getrlimit(getattr(resource,k))) for k in ("RLIMIT_AS","RLIMIT_CPU","RLIMIT_CORE","RLIMIT_FSIZE")}
    try:
        x=bytearray(600*1024*1024)
    except MemoryError:out["allocation_rejected"]=True
    else:out["allocation_rejected"]=False
    signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
    with tempfile.TemporaryFile() as f:
        try:
            f.write(b"x"*(5*1024*1024));f.flush()
        except OSError:out["file_limit_enforced"]=True
        else:out["file_limit_enforced"]=False
    print(json.dumps(out))
    return 0 if out["allocation_rejected"] and out["file_limit_enforced"] else 2
if __name__=="__main__":raise SystemExit(main())
