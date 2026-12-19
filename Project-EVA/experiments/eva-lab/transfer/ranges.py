"""Single byte range parser. Multiple ranges deliberately unsupported."""
import re
class Unsatisfiable(ValueError): pass
def byte_range(header,size):
    if size<0: raise ValueError("invalid size")
    if header is None: return (0,size,200)
    m=re.fullmatch(r"bytes=([0-9]*)-([0-9]*)",header)
    if not m or size==0: raise Unsatisfiable()
    a,b=m.groups()
    if not a:
        if not b or int(b)==0: raise Unsatisfiable()
        return (max(0,size-int(b)),size,206)
    start=int(a); end=min(size,int(b)+1) if b else size
    if start>=size or end<=start: raise Unsatisfiable()
    return (start,end,206)
def read_range(path,start,end,chunk_size=1024*1024):
    with path.open("rb") as f:
        f.seek(start)
        while start<end:
            data=f.read(min(chunk_size,end-start))
            if not data: raise IOError("unexpected EOF")
            start+=len(data); yield data
