import sqlite3,json,time,statistics,hashlib
def main():
    c=sqlite3.connect(":memory:")
    c.execute("CREATE TABLE jobs(id INTEGER PRIMARY KEY,kind TEXT,state TEXT,payload TEXT,result TEXT)")
    results=[]
    for n in (1000,10000,50000):
        c.execute("DELETE FROM jobs")
        c.executemany("INSERT INTO jobs VALUES(?,?,?,?,?)",((i,"event_review","SUCCEEDED",json.dumps({"document_id":str(i),"name":"synthetic.txt","revision":0}),json.dumps({"run_id":hashlib.md5(str(i).encode()).hexdigest(),"approval_required":True})) for i in range(n)))
        target=hashlib.md5(str(n-1).encode()).hexdigest()
        base="SELECT payload,result FROM jobs WHERE kind='event_review' AND state='SUCCEEDED'"
        def old():
            return [r for r in c.execute(base) if json.loads(r[1]).get("run_id")==target]
        def new():
            return list(c.execute(base+" AND json_extract(result,'$.run_id')=? LIMIT 2",(target,)))
        assert old()==new() and len(new())==1
        row={"history":n,"old_python_rows":n,"new_python_rows":1}
        for label,fn in (("old",old),("new",new)):
            times=[]
            for _ in range(7):
                t=time.perf_counter();fn();times.append((time.perf_counter()-t)*1000)
            row[label+"_median_ms"]=round(statistics.median(times),4)
        row["speedup"]=round(row["old_median_ms"]/row["new_median_ms"],2)
        row["query_plan"]=[r[3] for r in c.execute("EXPLAIN QUERY PLAN "+base+" AND json_extract(result,'$.run_id')=? LIMIT 2",(target,))]
        results.append(row)
    print(json.dumps({"sqlite":sqlite3.sqlite_version,"scope":"synthetic in-memory SQL comparison; no expression index, no API timing","repetitions":7,"results":results},indent=2))
if __name__=="__main__":main()
