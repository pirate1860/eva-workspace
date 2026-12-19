"""Immutable content storage, with local backend and S3 candidate adapter."""
from hashlib import sha256
from pathlib import Path
import os, tempfile
def digest(data): return sha256(data).hexdigest()
def keypath(key):
    if len(key)!=64 or any(c not in "0123456789abcdef" for c in key): raise ValueError("invalid hash")
    return f"objects/sha256/{key[:2]}/{key[2:4]}/{key}"
class LocalStorage:
    def __init__(self, root): self.root=Path(root)
    def put(self,data):
        key=digest(data); p=self.root/keypath(key); p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            fd,tmp=tempfile.mkstemp(dir=p.parent)
            try:
                with os.fdopen(fd,"wb") as f:
                    f.write(data); f.flush(); os.fsync(f.fileno())
                os.replace(tmp,p)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        if self.get(key)!=data: raise IOError("content mismatch")
        return key
    def get(self,key):
        data=(self.root/keypath(key)).read_bytes()
        if digest(data)!=key: raise IOError("integrity failure")
        return data
class S3Storage:
    def __init__(self,client,bucket): self.client=client; self.bucket=bucket
    def put(self,data):
        key=digest(data)
        self.client.put_object(Bucket=self.bucket,Key=keypath(key),Body=data)
        if self.get(key)!=data: raise IOError("content mismatch")
        return key
    def get(self,key):
        response=self.client.get_object(Bucket=self.bucket,Key=keypath(key))
        body=response["Body"]
        try: data=body.read()
        finally: body.close()
        if digest(data)!=key: raise IOError("integrity failure")
        return data
