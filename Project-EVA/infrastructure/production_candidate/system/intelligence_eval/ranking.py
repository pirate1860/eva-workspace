"""Bounded lexical intelligence; deliberately no model or external service."""
import math,re
from collections import Counter
from intelligence import features,vectors,similarity
from search_engine import norm
ALGORITHM="tfidf-multifield-v2"
MIN_SCORE=.16
MIN_BODY=.10
MIN_GROUP=.07
def feature_set(text):
    out=features(text)
    for word in re.findall(r"[\u3400-\u9fff]+",norm(text)):
        out.update(word[i:i+3] for i in range(len(word)-2))
    return out
def rank(records,key,groups,excluded=(),limit=10,mode="candidate"):
    # Only records with usable current body may participate; titles/tags cannot revive stale bodies.
    bodies={k:(features(r["body"]) if mode=="baseline" else feature_set(r["body"])) for k,r in records.items()}
    bodies={k:v for k,v in bodies.items() if v}
    if mode!="baseline":
        for k in list(bodies):
            if len(bodies[k])<6:del bodies[k]
    if key not in bodies:return {"related":[],"classifications":[],"source_ready":False}
    bv=vectors(bodies)
    tv=vectors({k:feature_set(re.sub(r"\.[a-z0-9]{1,8}$","",r["title"],flags=re.I)) for k,r in records.items() if k in bv})
    gv=vectors({k:feature_set(" ".join(r["tags"])) for k,r in records.items() if k in bv})
    scores={};related=[]
    for k in sorted(bv):
        if k==key:continue
        body,terms=similarity(bv[key],bv[k])
        title,_=similarity(tv[key],tv[k]);tag,_=similarity(gv[key],gv[k])
        score=body if mode=="baseline" else .80*body+.15*title+.05*tag
        if mode=="baseline":
            if score<=0:continue
        elif score<MIN_SCORE or body<MIN_BODY:continue
        scores[k]=score
        related.append({"id":k,"score":round(score,6),"shared_terms":terms,"components":{"body":round(body,6),"title":round(title,6),"tags":round(tag,6)}})
    related.sort(key=lambda r:(-scores[r["id"]],r["id"]))
    suggestions=[]
    for g,members in sorted(groups.items()):
        if g in excluded:continue
        members=set(members)&set(bv)-{key}
        if not members:continue
        score=sum(scores.get(k,0) for k in sorted(members))/len(members)
        if score<=0 or (mode!="baseline" and score<MIN_GROUP):continue
        examples=sorted((k for k in members if k in scores),key=lambda k:(-scores[k],k))[:3]
        suggestions.append({"id":g,"score":round(score,6),"eligible_members":len(members),"examples":[{"id":k,"score":round(scores[k],6)} for k in examples]})
    suggestions.sort(key=lambda r:(-r["score"],r["id"]))
    return {"related":related[:limit],"classifications":suggestions[:limit],"source_ready":True}
