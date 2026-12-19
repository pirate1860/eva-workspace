"""Read-only configuration preflight; never grants production approval."""
import os,json,importlib.util
REQUIRED=("EVA_PG_URL","EVA_S3_ENDPOINT","EVA_S3_BUCKET","EVA_S3_PREFIX")
def readiness(env=None,driver=None):
    env=os.environ if env is None else env
    driver=bool(importlib.util.find_spec("psycopg")) if driver is None else driver
    blockers=[]
    if not driver:blockers.append("psycopg3 missing")
    for k in REQUIRED:
        if not env.get(k):blockers.append(k+" missing")
    if env.get("EVA_CONFIRM_DISPOSABLE")!="YES":blockers.append("disposable confirmation missing")
    if all(env.get(k) for k in REQUIRED):
        try:
            from production import config
            url,endpoint,bucket,prefix=config(env)
            if not url.database.startswith("eva_test_"):blockers.append("dedicated eva_test_ database required")
            if url.query.get("sslmode")!="verify-full":blockers.append("PG sslmode=verify-full required")
            if not url.host:blockers.append("explicit PG host required")
            if not prefix.startswith("eva-candidate/test-"):blockers.append("dedicated test prefix required")
        except (ValueError,KeyError,TypeError):blockers.append("invalid isolated service configuration")
    return {"status":"BLOCKED" if blockers else "READY_FOR_EXPLICIT_LIVE_ATTEMPT","blockers":blockers,
            "configuration_present":{k:bool(env.get(k)) for k in REQUIRED},
            "driver_present":driver,"release":"BLOCKED","network_attempted":False}
def require_live(env=None):
    r=readiness(env)
    if r["blockers"]:raise RuntimeError("; ".join(r["blockers"]))
def main():
    r=readiness();print(json.dumps(r,indent=2));return 2 if r["blockers"] else 0
if __name__=="__main__":raise SystemExit(main())
