"""Experimental lexical ranking with short-text support and group evidence."""
from intelligence import features,vectors,similarity
from .ranking import feature_set
def rank(records,key,groups,excluded=(),limit=10):
    bodies={k:feature_set(r["body"]) for k,r in records.items()}
    bodies={k:v for k,v in bodies.items() if v}
    if key not in bodies:return {"related":[],"classifications":[],"source_ready":False}
    bv=vectors(bodies)
    tv=vectors({k:feature_set(records[k]["title"]) for k in bodies})
    gv=vectors({k:feature_set(" ".join(records[k]["tags"])) for k in bodies})
    scores={}; related=[]
    for k in sorted(bv):
        if k==key:continue
        body,terms=similarity(bv[key],bv[k])
        title,_=similarity(tv[key],tv[k]);tag,_=similarity(gv[key],gv[k])
        score=.85*body+.10*title+.05*tag
        # Short text needs corroboration or near-exact body overlap.
        if body<.15 or score<.18:continue
        if min(len(bodies[key]),len(bodies[k]))<6 and not (body>=.45 and (title>=.20 or tag>=.5)):continue
        scores[k]=score
        related.append(dict(id=k,score=round(score,6),shared_terms=terms,components=dict(body=round(body,6),title=round(title,6),tags=round(tag,6))))
    related.sort(key=lambda r:(-scores[r["id"]],r["id"]))
    suggestions=[]
    for g,members in sorted(groups.items()):
        if g in excluded:continue
        members=(set(members)&set(bv))-{key}
        if not members:continue
        hits=sorted((k for k in members if k in scores),key=lambda k:(-scores[k],k))
        if not hits:continue
        coverage=len(hits)/len(members)
        mean=sum(scores[k] for k in hits)/len(members)
        score=.7*mean+.3*scores[hits[0]]
        if score<.16 or (len(members)>2 and coverage<.34):continue
        suggestions.append(dict(id=g,score=round(score,6),eligible_members=len(members),support=len(hits),coverage=round(coverage,6),examples=[dict(id=k,score=round(scores[k],6)) for k in hits[:3]]))
    suggestions.sort(key=lambda r:(-r["score"],r["id"]))
    return dict(related=related[:limit],classifications=suggestions[:limit],source_ready=True)
