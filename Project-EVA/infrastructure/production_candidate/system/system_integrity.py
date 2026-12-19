"""Offline diagnostics; never deletes or automatically repairs data."""
from server_system import check_schema
from maintenance import inventory
from sqlalchemy import text,select,create_engine
from pathlib import Path
import json,sqlite3
from search.index_engine import projection,integrity
from ocr.ocr_engine import source
def check(path):
    check_schema(path)
    result=inventory(path)
    db=create_engine("sqlite://",creator=lambda:sqlite3.connect((Path(path)/"eva.sqlite").resolve().as_uri()+"?mode=ro",uri=True))
    try:
        with db.connect() as c:
            checks={
                "orphan custom field library":"SELECT f.id FROM custom_fields f LEFT JOIN libraries l ON l.id=f.library_id WHERE l.id IS NULL",
                "invalid custom value scope":"SELECT v.document_id FROM custom_values v LEFT JOIN documents d ON d.id=v.document_id LEFT JOIN custom_fields f ON f.id=v.field_id WHERE d.id IS NULL OR f.id IS NULL OR d.library_id<>f.library_id",
                "orphan named version":"SELECT n.document_id FROM named_versions n LEFT JOIN document_versions v ON v.document_id=n.document_id AND v.number=n.revision WHERE v.document_id IS NULL",
                "orphan OCR version":"SELECT o.document_id FROM ocr_pages o LEFT JOIN document_versions v ON v.document_id=o.document_id AND v.number=o.revision AND v.sha256=o.sha256 WHERE v.document_id IS NULL",
                "orphan external library":"SELECT r.id FROM external_roots r LEFT JOIN libraries l ON l.id=r.library_id WHERE l.id IS NULL",
                "orphan index document":"SELECT p.document_id FROM search_projection p LEFT JOIN documents d ON d.id=p.document_id WHERE d.id IS NULL"}
            for label,sql in checks.items():
                for key, in c.execute(text(sql)):result["issues"].append(label+": "+key)
            from smart_groups import smart_groups,STRUCTURED_PREFIX
            from structured_groups import decode,encode_definition,Definition
            for row in c.execute(select(smart_groups)).mappings():
                if row["query"].startswith(STRUCTURED_PREFIX):
                    try:
                        query=decode(row)
                        encode_definition(c,row["library_id"],Definition(name=row["name"],**query.model_dump(exclude={"limit","offset"})))
                    except (ValueError,KeyError,TypeError):
                        result["issues"].append("invalid structured smart group: "+row["id"])
            from jobs.job_queue import jobs
            from schema import docs,versions
            from engine import sessions
            for row in c.execute(select(jobs)).mappings():
                k=row["id"]
                try:
                    payload=json.loads(row["payload"])
                    if not isinstance(payload,dict):raise ValueError()
                    if row["state"]=="SUCCEEDED":
                        receipt=json.loads(row["result"])
                        if not isinstance(receipt,dict):raise ValueError()
                    elif row["result"] is not None:raise ValueError()
                    if row["kind"]=="batch_commit_receipt":
                        if row["state"]!="SUCCEEDED":raise ValueError()
                        files=payload["files"];items=receipt["documents"]
                        if not isinstance(files,list) or not isinstance(items,list) or len(files)!=len(items):raise ValueError()
                        expected={tuple(path):sid for path,sid in files}
                        if len(expected)!=len(files) or len({tuple(i["path"]) for i in items})!=len(items):raise ValueError()
                        for i in items:
                            sid=expected[tuple(i["path"])]
                            session=c.execute(select(sessions).where(sessions.c.id==sid)).mappings().one_or_none()
                            if not session or session["state"]!="COMMITTED" or session["document_id"]!=i["document_id"] or session["expected_hash"]!=i["sha256"] or session["owner"]!=payload["actor"] or session["library_id"]!=payload["library"] or session["group_id"]!=payload["group"]:raise ValueError()
                            original=c.execute(select(versions.c.sha256).where(versions.c.document_id==i["document_id"],versions.c.number==0)).scalar_one_or_none()
                            if original!=i["sha256"]:raise ValueError()
                    elif row["kind"]=="event_subscription":
                        import re
                        from smart_rules import rules
                        if not re.fullmatch("event-sub:[a-f0-9]{64}",row["dedup_key"]):raise ValueError()
                        if row["state"] not in ("SUCCEEDED","CANCELLED"):raise ValueError()
                        if row["state"]=="SUCCEEDED" and receipt!={"registered":True}:raise ValueError()
                        if type(payload["duration_minutes"]) is not int or not 1<=payload["duration_minutes"]<=1440:raise ValueError()
                        if payload["expires_at"]!=row["available_at"]+payload["duration_minutes"]*60000:raise ValueError()
                        if type(payload["rule_revision"]) is not int or payload["rule_revision"]<0:raise ValueError()
                        lib=c.execute(select(rules.c.library_id).where(rules.c.id==payload["rule_id"])).scalar_one_or_none()
                        if lib!=payload["library_id"]:raise ValueError()
                    elif row["kind"]=="event_review":
                        import hashlib
                        from smart_rules import runs
                        sid=payload["subscription_id"]
                        if row["dedup_key"]!="event:"+sid:raise ValueError()
                        parent=c.execute(select(jobs).where(jobs.c.id==sid)).mappings().one_or_none()
                        if not parent or parent["kind"]!="event_subscription" or parent["state"]!="SUCCEEDED":raise ValueError()
                        v=json.loads(parent["payload"])
                        if any(v[k]!=payload[k] for k in ("actor","rule_id","rule_revision","library_id")):raise ValueError()
                        if type(payload["revision"]) is not int or payload["revision"]<0:raise ValueError()
                        if "extraction_job_id" in payload:
                            upstream=c.execute(select(jobs).where(jobs.c.id==payload["extraction_job_id"])).mappings().one_or_none()
                            if not upstream or upstream["kind"]!="extract_body":raise ValueError()
                            up=json.loads(upstream["payload"])
                            if any(up[k]!=payload[k] for k in ("actor","document_id","revision","name")):raise ValueError()
                            ocr=c.execute(select(jobs).where(jobs.c.dedup_key=="chain:"+upstream["id"]+":auto_ocr")).mappings().one_or_none()
                            if ocr:
                                op=json.loads(ocr["payload"]);src=op["source"]
                                if ocr["kind"]!="auto_ocr" or op["actor"]!=payload["actor"] or (src["id"],src["revision"],src["name"])!=(payload["document_id"],payload["revision"],payload["name"]):raise ValueError()
                            if row["state"]=="SUCCEEDED" and receipt!={"outcome":"BODY_UNAVAILABLE"}:
                                if upstream["state"]!="SUCCEEDED" or json.loads(upstream["result"]).get("outcome") not in ("READY","EMPTY"):raise ValueError()
                                if ocr and ocr["state"]!="SUCCEEDED":raise ValueError()
                        if row["state"]=="SUCCEEDED" and receipt not in ({"outcome":"NO_MATCH"},{"outcome":"BODY_UNAVAILABLE"}):
                            rid=hashlib.sha256(("event:"+sid).encode()).hexdigest()[:32]
                            if receipt["run_id"]!=rid or receipt["approval_required"] is not True:raise ValueError()
                            run=c.execute(select(runs).where(runs.c.id==rid)).mappings().one_or_none()
                            if not run or (run["actor"],run["rule_id"],run["preview_digest"])!=(payload["actor"],payload["rule_id"],receipt["preview_digest"]):raise ValueError()
                            value=json.loads(run["result"]) if run["result"] else {}
                            if "scope" in value and value["scope"]!={k:payload[k] for k in ("document_id","revision","name")}:raise ValueError()
                    elif row["kind"]=="periodic_review":
                        import hashlib,re
                        from smart_rules import runs,rules
                        series=payload["series"];ordinal=payload["ordinal"];remaining=payload["remaining"];interval=payload["interval_ms"]
                        if not isinstance(series,str) or not re.fullmatch("[a-f0-9]{64}",series):raise ValueError()
                        if any(type(v) is not int for v in (ordinal,remaining,interval,payload["revision"])):raise ValueError()
                        if not (1<=ordinal<=30 and 1<=remaining<=30 and 2<=ordinal+remaining-1<=30 and 60000<=interval<=86400000 and payload["revision"]>=0):raise ValueError()
                        if row["dedup_key"]!="review:"+series+":"+str(ordinal) or row["initial_delay"]!=interval:raise ValueError()
                        rule=c.execute(select(rules.c.library_id).where(rules.c.id==payload["rule_id"])).scalar_one_or_none()
                        if rule!=payload["library_id"]:raise ValueError()
                        if row["state"]=="SUCCEEDED":
                            rid=hashlib.sha256((series+":"+str(ordinal)).encode()).hexdigest()[:32]
                            if receipt["run_id"]!=rid or receipt["approval_required"] is not True:raise ValueError()
                            if any(type(receipt[v]) is not int for v in ("matched","changed")) or not 0<=receipt["changed"]<=receipt["matched"]<=100:raise ValueError()
                            run=c.execute(select(runs).where(runs.c.id==rid)).mappings().one_or_none()
                            if not run or (run["actor"],run["rule_id"],run["preview_digest"])!=(payload["actor"],payload["rule_id"],receipt["preview_digest"]):raise ValueError()
                            if remaining>1:
                                successor=c.execute(select(jobs).where(jobs.c.dedup_key=="review:"+series+":"+str(ordinal+1))).mappings().one_or_none()
                                if not successor or successor["kind"]!="periodic_review" or json.loads(successor["payload"])!={**payload,"ordinal":ordinal+1,"remaining":remaining-1}:raise ValueError()
                    elif row["kind"]=="approved_rule":
                        from smart_rules import runs
                        run=c.execute(select(runs).where(runs.c.id==payload["run_id"])).mappings().one_or_none()
                        if not run or (run["actor"],run["rule_id"],run["preview_digest"])!=(payload["actor"],payload["rule_id"],payload["preview_digest"]):raise ValueError()
                        if row["state"]=="SUCCEEDED" and (run["result"] is None or json.loads(run["result"])!=receipt):raise ValueError()
                except (ValueError,TypeError,KeyError,AttributeError,IndexError):
                    result["issues"].append("invalid job payload or receipt: "+k)
            from smart_rules import runs
            for rr in c.execute(select(runs)).mappings():
                try:
                    if rr["result"] is None:continue
                    v=json.loads(rr["result"])
                    if not isinstance(v,dict):raise ValueError()
                    if "approval_state" in v:
                        state=v["approval_state"]
                        if state=="PENDING":
                            if set(v)-{"scope","parser_mode"}!={"approval_state","expires_at"} or type(v["expires_at"]) is not int or v["expires_at"]<=0:raise ValueError()
                            if "parser_mode" in v and v["parser_mode"] not in ("inline","process"):raise ValueError()
                            if "scope" in v:
                                sc=v["scope"]
                                if set(sc)!={"document_id","revision","name"} or type(sc["revision"]) is not int or sc["revision"]<0 or not isinstance(sc["name"],str) or not isinstance(sc["document_id"],str):raise ValueError()
                        elif state not in {"REVOKED","RESTORED_REVOKED"} or set(v)!={"approval_state"}:raise ValueError()
                    elif v.get("run_id")!=rr["id"] or any(type(v.get(k)) is not int for k in ("matched","changed")) or not 0<=v["changed"]<=v["matched"]<=100:raise ValueError()
                except (ValueError,TypeError,KeyError):
                    result["issues"].append("invalid approval receipt: "+rr["id"])
            for key in c.execute(select(projection.c.document_id)).scalars():
                r=integrity(c,key,source)
                if r["state"]=="CORRUPT":result["issues"].append("corrupt index: "+key)
                elif r["state"]!="VALID":result["warnings"].append("noncurrent index: "+key)
    finally:db.dispose()
    result["ok"]=not result["issues"];return result
if __name__=="__main__":
    import argparse,json
    p=argparse.ArgumentParser();p.add_argument("path");p.add_argument("--offline",action="store_true");a=p.parse_args()
    if not a.offline:p.error("stop all writers and confirm --offline")
    r=check(a.path);print(json.dumps(r,indent=2));raise SystemExit(0 if r["ok"] else 1)
