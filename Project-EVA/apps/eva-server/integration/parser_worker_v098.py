"""Standalone bounded parser worker. Resource limits are not a security sandbox."""
import sys,json,os
def apply_limits():
    if sys.platform!="linux":raise SystemExit(78)
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(512*1024*1024,512*1024*1024))
    resource.setrlimit(resource.RLIMIT_CPU,(5,6))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_FSIZE,(4*1024*1024,4*1024*1024))

def main():
    apply_limits()
    # Import using the same trusted bootstrap paths as the system.
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"infrastructure/production_candidate/system"))
    from server_system import source
    from processing import extract,MAX_BYTES
    data=sys.stdin.buffer.read(MAX_BYTES+1)
    name=sys.argv[1]
    mime,state,text=extract(data,name)
    print(json.dumps({"mime":mime,"state":state,"text":text},ensure_ascii=True))
if __name__=="__main__":main()
