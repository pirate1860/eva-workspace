"""Bounded S3 CAS candidate: conditional creation, full digest verification."""
import hashlib,base64
from botocore.exceptions import ClientError
MAX_BYTES=32*1024*1024
def digest(data):return hashlib.sha256(data).hexdigest()
def keypath(key):
    if len(key)!=64 or any(c not in "0123456789abcdef" for c in key):raise ValueError("invalid digest")
    return f"objects/sha256/{key[:2]}/{key[2:4]}/{key}"
class VerifiedS3:
    def __init__(self,client,bucket,prefix):
        if not bucket or not prefix or prefix.startswith("/") or ".." in prefix.split("/"):raise ValueError("invalid namespace")
        self.client=client;self.bucket=bucket;self.prefix=prefix.rstrip("/")
    def key(self,d):return self.prefix+"/"+keypath(d)
    def put(self,data):
        if len(data)>MAX_BYTES:raise ValueError("candidate size limit")
        d=digest(data)
        try:
            self.client.put_object(Bucket=self.bucket,Key=self.key(d),Body=data,IfNoneMatch="*",ChecksumSHA256=base64.b64encode(bytes.fromhex(d)).decode())
        except ClientError as e:
            if e.response.get("ResponseMetadata",{}).get("HTTPStatusCode")!=412:raise
        if self.get(d)!=data:raise IOError("CAS collision or corruption")
        return d
    def get(self,d):
        r=self.client.get_object(Bucket=self.bucket,Key=self.key(d))
        body=r["Body"]
        try:
            if not 0<=r["ContentLength"]<=MAX_BYTES:raise IOError("object size limit")
            data=body.read(MAX_BYTES+1)
            if len(data)!=r["ContentLength"] or digest(data)!=d:raise IOError("object integrity failure")
            return data
        finally:body.close()
