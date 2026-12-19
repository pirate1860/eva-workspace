"""Read-only hierarchical tag projection with exact document counts."""
from sqlalchemy import select
from fastapi import Request,HTTPException
from schema import docs
from organization import tags
def segments(tag):
    parts=tag.split("/")
    return parts if len(parts)<=8 and all(p and p==p.strip() and p not in (".","..") for p in parts) else None
def project(rows):
    nodes={};flat={}
    for tag,doc in rows:
        parts=segments(tag)
        if parts is None:
            flat.setdefault(tag,set()).add(doc);continue
        for n in range(1,len(parts)+1):
            path="/".join(parts[:n])
            node=nodes.setdefault(path,{"path":path,"parent":"/".join(parts[:n-1]) or None,"name":parts[n-1],"direct":set(),"subtree":set()})
            node["subtree"].add(doc)
            if n==len(parts):node["direct"].add(doc)
    return {"nodes":[{"path":k,"parent":v["parent"],"name":v["name"],"direct_count":len(v["direct"]),"subtree_count":len(v["subtree"])} for k,v in sorted(nodes.items())],
            "flat_tags":[{"tag":k,"count":len(v)} for k,v in sorted(flat.items())]}
def install(app,db,sec,auth):
    @app.get("/system/libraries/{lib}/tag-tree")
    def tree(lib:str,req:Request):
        def op(u):
            sec.require(u,lib)
            with db.connect() as c:
                rows=list(c.execute(select(tags.c.tag,tags.c.document_id).join(docs,docs.c.id==tags.c.document_id).where(docs.c.library_id==lib,docs.c.trashed==False).limit(10001)))
            if len(rows)>10000:raise HTTPException(409,"tag tree reference limit")
            return project(rows)
        return auth(req,"tag_tree",lib,op)
