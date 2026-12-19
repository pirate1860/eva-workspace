"""Read-only JSON inventory. No translations are copied to output."""
import argparse, json, pathlib, hashlib, csv
def scan(base):
    rows=[]
    for path in sorted(base.rglob("*.json")):
        if path.is_symlink(): continue
        raw=path.read_bytes()
        duplicate=[]
        def pairs(items):
            d={}
            for key,val in items:
                if key in d: duplicate.append(key)
                d[key]=val
            return d
        try:
            obj=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=pairs)
            if not isinstance(obj,dict): raise ValueError("not a mapping")
            rows.append([str(path.relative_to(base)),len(obj),sum(isinstance(v,str) and bool(v.strip()) for v in obj.values()),len(duplicate),hashlib.sha256(raw).hexdigest(),"ok"])
        except (ValueError,UnicodeError) as e:
            rows.append([str(path.relative_to(base)),0,0,0,hashlib.sha256(raw).hexdigest(),type(e).__name__])
    return rows
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("translations",type=pathlib.Path)
    ap.add_argument("output",type=pathlib.Path)
    args=ap.parse_args()
    if not args.translations.is_dir(): ap.error("missing translations directory")
    rows=scan(args.translations)
    with args.output.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["path","unique_keys","nonempty_strings","duplicate_key_occurrences","sha256","status"])
        w.writerows(rows)
