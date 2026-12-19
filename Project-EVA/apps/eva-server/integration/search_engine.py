"""Bounded reference search, not a production inverted index."""
import re,unicodedata
from sqlalchemy import select,and_
from schema import docs,versions
from processing import cache,PARSER_VERSION
from organization import tags,properties
from security import grants
from fastapi import Request,HTTPException,Query
from pydantic import BaseModel,Field

FIELDS={"name","body","tag","comment"}
def norm(s):return unicodedata.normalize("NFKC",s).casefold()
def search_body(row):
    if not row:return None
    text=row["text"]
    if row.get("ocr_engine"):
        # Remove horizontal whitespace only between Han characters; preserve lines and Latin spaces.
        text=re.sub(r"(?<=[\u3400-\u4dbf\u4e00-\u9fff])[ \t\u3000]+(?=[\u3400-\u4dbf\u4e00-\u9fff])","",text)
    return text
TOKEN=re.compile(r'\s*(?:(?P<quoted>"(?:[^"\\]|\\["\\])*")|(?P<word>[^\s():"]+)|(?P<punct>[():]))')
def parse(query):
    if len(query)>2048:raise ValueError("query too long")
    ts=[];pos=0
    while pos<len(query):
        if not query[pos:].strip():break
        m=TOKEN.match(query,pos)
        if not m:raise ValueError("invalid query")
        ts.append((m.lastgroup,m.group(m.lastgroup)));pos=m.end()
        if len(ts)>128:raise ValueError("too many tokens")
    i=0
    def peek():return ts[i] if i<len(ts) else ("","")
    def eat():
        nonlocal i
        t=peek()
        if not t[0]:raise ValueError("unexpected end")
        i+=1;return t
    def isop(s):return peek()==("word",s)
    def atom(depth):
        if depth>20:raise ValueError("nesting limit")
        if isop("NOT"):
            eat();return ("not",atom(depth+1))
        if peek()==("punct","("):
            eat();a=expr(depth+1)
            if eat()!=("punct",")"):raise ValueError("expected )")
            return a
        kind,v=eat()
        if kind not in ("word","quoted") or (kind=="word" and v in ("AND","OR","NOT")):raise ValueError("expected term")
        field="any"
        if peek()==("punct",":"):
            if kind!="word" or v not in FIELDS:raise ValueError("unknown field")
            field=v;eat();kind,v=eat()
            if kind not in ("word","quoted") or (kind=="word" and v in ("AND","OR","NOT")):raise ValueError("expected field value")
        if kind=="quoted":v=re.sub(r'\\(["\\])',r'\1',v[1:-1])
        v=norm(v)
        if not v.strip():raise ValueError("empty term")
        return ("term",field,v)
    def conjunction(depth):
        a=atom(depth)
        while peek()[0] and peek()!=("punct",")") and not isop("OR"):
            if isop("AND"):eat()
            a=("and",a,atom(depth))
        return a
    def expr(depth):
        a=conjunction(depth)
        while isop("OR"):
            eat();a=("or",a,conjunction(depth))
        return a
    if not ts:raise ValueError("empty query")
    a=expr(0)
    if i!=len(ts):raise ValueError("trailing tokens")
    return a
def evaluate(ast,fields):
    """Three-valued logic: missing body is unknown, including under NOT."""
    op=ast[0]
    if op=="term":
        field,term=ast[1:]
        keys=FIELDS if field=="any" else [field]
        score=0;unknown=False
        for key in keys:
            val=fields.get(key)
            if val is None:unknown=True;continue
            if any(term in norm(s) for s in val):score+=dict(name=5,tag=4,comment=2,body=1)[key]
        return (True,score) if score else (None if unknown else False,0)
    a,sa=evaluate(ast[1],fields)
    if op=="not":return (None if a is None else not a,0)
    b,sb=evaluate(ast[2],fields)
    if op=="and":
        return (False,0) if False in (a,b) else (None,0) if None in (a,b) else (True,sa+sb)
    return (True,(sa if a else 0)+(sb if b else 0)) if True in (a,b) else (None,0) if None in (a,b) else (False,0)
def snippet(text,ast):
    if not text:return ""
    # Plain text only; offsets into normalized strings are not original offsets.
    return text[:240]
class Search(BaseModel):
    query:str=Field(min_length=1,max_length=2048)
    library_id:str
    limit:int=Field(default=50,ge=1,le=100)
def execute_query(db,sec,u,library_id,ast,limit=50,source=None,eligible=None,offset=0):
    sec.require(u,library_id)
    with db.connect() as c:
        query=select(docs.c.id,docs.c.name,docs.c.revision).where(docs.c.library_id==library_id,docs.c.trashed==False)
        if eligible is not None:query=query.where(docs.c.id.in_(eligible))
        rows=list(c.execute(query.order_by(docs.c.id).limit(1001)).mappings())
        if len(rows)>1000:raise HTTPException(409,"reference search limit: 1000 documents")
        out=[];missing=0;characters=0
        for d in rows:
            if eligible is not None and d["id"] not in eligible:continue
            q=select(cache.c.text,cache.c.state).join(versions,and_(versions.c.document_id==cache.c.document_id,versions.c.number==cache.c.revision,versions.c.sha256==cache.c.sha256)).where(cache.c.document_id==d["id"],cache.c.revision==d["revision"],cache.c.source_name==d["name"],cache.c.parser_version==PARSER_VERSION)
            hit=source(c,d["id"]) if source else c.execute(q).mappings().one_or_none()
            body=hit["text"] if hit and hit["state"] in ("READY","EMPTY","TRUNCATED") else None
            # Truncated text cannot establish absence; conservatively mark body unknown.
            if hit and hit["state"]=="TRUNCATED":body=None
            if body is None:missing+=1
            else:
                characters+=len(body)
                if characters>20_000_000:raise HTTPException(409,"reference search text budget exceeded")
            ts=list(c.execute(select(tags.c.tag).where(tags.c.document_id==d["id"])).scalars())
            comment=c.execute(select(properties.c.comment).where(properties.c.document_id==d["id"])).scalar_one_or_none() or ""
            yes,score=evaluate(ast,{"name":[d["name"]],"body":None if body is None else [search_body(hit)],"tag":ts,"comment":[comment]}) if ast is not None else (True,0)
            if yes is True:out.append({**dict(d),"score":score,"snippet":snippet(body,ast)})
        out.sort(key=lambda d:(-d["score"],norm(d["name"]),d["id"]))
        return {"results":out[offset:offset+limit],"total":len(out),"examined":len(rows),"body_unavailable":missing,"mode":"reference-scan"}

def install(app,db,repo,sec,authorized,source=None):
    @app.post("/search")
    def search(x:Search,req:Request):
        try:ast=parse(x.query)
        except ValueError as e:raise HTTPException(400,str(e))
        def op(u):
            return execute_query(db,sec,u,x.library_id,ast,x.limit,source)
        return authorized(req,"search",x.library_id,op)
