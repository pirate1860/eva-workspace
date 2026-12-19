import json,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import bootstrap
sys.path.insert(0,str(HERE.parent))
from intelligence_eval.ranking import rank
from intelligence_eval.ranking_v3 import rank as rank3
def evaluate():
    path=HERE/"holdout_v051.json"; data=json.loads(path.read_text())
    records={r["id"]:r for r in data["records"]}
    groups={g:{k for k,r in records.items() if r["group"]==g} for g in sorted({r["group"] for r in records.values() if r["group"]})}
    out={}
    for mode in ("baseline","candidate","v3"):
        metrics={k:[] for k in ("precision_at_3","recall_at_3","mrr_at_3","classification_top1","noise_abstention","short_recall_at_3","mixed_recall_at_3")}
        for k,r in records.items():
            result=rank3(records,k,groups,limit=3) if mode=="v3" else rank(records,k,groups,limit=3,mode=mode)
            ids=[x["id"] for x in result["related"]]
            if k in data["noise"]:
                metrics["noise_abstention"].append(int(not ids and not result["classifications"]));continue
            gold=set(data["relevance"][k]);hits=len(set(ids)&gold)
            metrics["precision_at_3"].append(hits/3);metrics["recall_at_3"].append(hits/len(gold))
            metrics["mrr_at_3"].append(next((1/(i+1) for i,x in enumerate(ids) if x in gold),0))
            metrics["classification_top1"].append(int(bool(result["classifications"]) and result["classifications"][0]["id"] in data["classes"][k]))
            if k in ("b3","c3","d3","e3","f3"):metrics["short_recall_at_3"].append(hits/len(gold))
            if k in ("m1","m2"):metrics["mixed_recall_at_3"].append(hits/len(gold))
        out[mode]={k:round(sum(v)/len(v),6) for k,v in metrics.items()}
    return {"corpus_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"metrics":out}
if __name__=="__main__":print(json.dumps(evaluate(),indent=2))
