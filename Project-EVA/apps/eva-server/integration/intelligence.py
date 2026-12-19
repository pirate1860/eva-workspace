"""Explainable, bounded TF-IDF reference implementation; no external model."""
import math,re
from collections import Counter
from sqlalchemy import select,and_
from schema import docs,versions,groups,placements
from processing import cache,PARSER_VERSION
from search_engine import norm
from fastapi import Request,HTTPException,Query

def features(text):
    result=Counter()
    for word in re.findall(r'[\u3400-\u9fff]+|[a-z0-9]+',norm(text)):
        if re.fullmatch(r'[\u3400-\u9fff]+',word):
            result.update([word] if len(word)==1 else (word[i:i+2] for i in range(len(word)-1)))
        else:result[word]+=1
    return result

def vectors(corpus):
    df=Counter()
    for counts in corpus.values():df.update(counts.keys())
    n=len(corpus);out={}
    for key,counts in corpus.items():
        v={t:(1+math.log(f))*(1+math.log((n+1)/(df[t]+1))) for t,f in counts.items()}
        length=math.sqrt(sum(x*x for x in v.values()))
        out[key]={t:x/length for t,x in v.items()} if length else {}
    return out

def similarity(a,b):
    parts={t:a[t]*b[t] for t in sorted(a.keys()&b.keys())}
    return min(1.0,sum(parts.values())),sorted(parts,key=lambda t:(-parts[t],t))[:8]

def recommend(db,sec,u,key,limit,source=None,ranker=None):
    lib=sec.document(u,key)
    with db.connect() as c:
        rows=list(c.execute(select(docs.c.id,docs.c.name,docs.c.revision).where(docs.c.library_id==lib,docs.c.trashed==False).order_by(docs.c.id).limit(501)).mappings())
        if len(rows)>500:raise HTTPException(409,"reference corpus limit 500")
        names={r["id"]:r["name"] for r in rows}
        if key not in names:raise HTTPException(404,"resource not found")
        corpus={};records={};unavailable=0;budget=0
        for d in rows:
            q=select(cache.c.text).join(versions,and_(versions.c.document_id==cache.c.document_id,versions.c.number==cache.c.revision,versions.c.sha256==cache.c.sha256)).where(cache.c.document_id==d["id"],cache.c.revision==d["revision"],cache.c.source_name==d["name"],cache.c.parser_version==PARSER_VERSION,cache.c.state=="READY")
            if source:
                hit=source(c,d["id"]);text=hit["text"] if hit and hit["state"]=="READY" else None
            else:text=c.execute(q).scalar_one_or_none()
            if text is None:unavailable+=1;continue
            budget+=len(text)
            if budget>5_000_000:raise HTTPException(409,"reference corpus text budget exceeded")
            f=features(text)
            if f:
                corpus[d["id"]]=f
                if ranker:
                    from organization import tags
                    records[d["id"]]={"body":text,"title":d["name"],"tags":list(c.execute(select(tags.c.tag).where(tags.c.document_id==d["id"])).scalars())}
        base={"algorithm":"tfidf-char-bigram-v1","body_unavailable":unavailable,"eligible":len(corpus),"source_ready":key in corpus}
        if ranker:
            memberships={}
            for g,k in c.execute(select(placements.c.group_id,placements.c.document_id).where(placements.c.library_id==lib)):
                memberships.setdefault(g,set()).add(k)
            group_names=dict(c.execute(select(groups.c.id,groups.c.name).where(groups.c.library_id==lib)).all())
            result=ranker(records,key,memberships,excluded=[g for g,ks in memberships.items() if key in ks],limit=limit)
            for r in result["related"]:r["name"]=names[r["id"]]
            for r in result["classifications"]:
                r["name"]=group_names[r["id"]]
                for e in r["examples"]:e["name"]=names[e["id"]]
            return {**base,**result,"algorithm":"tfidf-multifield-v2","experimental":True}
        if key not in corpus:return {**base,"related":[],"classifications":[]}
        v=vectors(corpus);related=[];scores={}
        for k in sorted(v):
            if k==key:continue
            score,terms=similarity(v[key],v[k])
            if score>0:
                scores[k]=score
                related.append({"id":k,"name":names[k],"score":round(score,6),"shared_terms":terms})
        related.sort(key=lambda r:(-scores[r["id"]],r["id"]))
        # Mean similarity across all eligible members, including zero scores.
        # Source itself never contributes; existing placements excluded.
        memberships={}
        for g,k in c.execute(select(placements.c.group_id,placements.c.document_id).where(placements.c.library_id==lib)):
            if k in v:memberships.setdefault(g,set()).add(k)
        suggestions=[]
        for g,name in c.execute(select(groups.c.id,groups.c.name).where(groups.c.library_id==lib)):
            members=memberships.get(g,set())
            if key in members or not members:continue
            score=sum(scores.get(k,0) for k in sorted(members))/len(members)
            if score>0:
                examples=sorted((k for k in members if k in scores),key=lambda k:(-scores[k],k))[:3]
                suggestions.append({"id":g,"name":name,"score":round(score,6),"eligible_members":len(members),"examples":[{"id":k,"name":names[k],"score":round(scores[k],6)} for k in examples]})
        suggestions.sort(key=lambda r:(-r["score"],r["id"]))
        return {**base,"related":related[:limit],"classifications":suggestions[:limit]}

def install(app,db,repo,sec,authorized,source=None):
    @app.get("/documents/{key}/intelligence")
    def intelligence(key:str,req:Request,limit:int=Query(default=10,ge=1,le=30)):
        return authorized(req,"knowledge_intelligence",key,lambda u:recommend(db,sec,u,key,limit,source))
