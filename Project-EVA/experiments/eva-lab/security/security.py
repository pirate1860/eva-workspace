"""Single-process security experiment. Never expose the legacy laboratory APIs."""
import hashlib,hmac,secrets,time,re
from threading import RLock
from sqlalchemy import Table,Column,String,LargeBinary,BigInteger,Boolean,ForeignKey,CheckConstraint,select,insert,update,delete
from schema import metadata,libraries,groups,docs
from repository import uid
from engine import sessions

users=Table("users",metadata,Column("id",String(36),primary_key=True),Column("username",String(128),unique=True,nullable=False),Column("salt",LargeBinary,nullable=False),Column("password_hash",LargeBinary,nullable=False),Column("active",Boolean,nullable=False))
grants=Table("library_grants",metadata,Column("user_id",String(36),ForeignKey("users.id"),primary_key=True),Column("library_id",String(36),ForeignKey("libraries.id"),primary_key=True),Column("role",String(16),nullable=False),CheckConstraint("role in ('reader','editor','owner')"))
tokens=Table("auth_sessions",metadata,Column("digest",String(64),primary_key=True),Column("user_id",String(36),ForeignKey("users.id"),nullable=False),Column("expires_at",BigInteger,nullable=False),Column("revoked",Boolean,nullable=False))
audit=Table("audit_events",metadata,Column("id",String(36),primary_key=True),Column("actor",String(36),nullable=True),Column("action",String(64),nullable=False),Column("target",String(128),nullable=False),Column("outcome",String(16),nullable=False),Column("occurred_at",BigInteger,nullable=False))
class Unauthorized(Exception): pass
class Denied(Exception): pass
class Security:
    def __init__(self,db,clock=time.time,ttl=3600,create_schema=True):
        self.db=db; self.clock=clock; self.ttl=ttl; self.lock=RLock()
        if create_schema:metadata.create_all(db)
    @staticmethod
    def password_hash(password,salt):
        return hashlib.scrypt(password.encode("utf-8"),salt=salt,n=2**17,r=8,p=1,maxmem=256*1024*1024,dklen=32)
    @staticmethod
    def token_hash(token): return hashlib.sha256(token.encode()).hexdigest()
    def add_user(self,username,password):
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}",username) or not 12<=len(password)<=256: raise ValueError("invalid credentials")
        salt=secrets.token_bytes(16); key=uid()
        with self.lock,self.db.begin() as c:
            c.execute(insert(users).values(id=key,username=username,salt=salt,password_hash=self.password_hash(password,salt),active=True))
        return key
    def grant(self,user,library,role):
        # Trusted operator only, no exposed HTTP endpoint.
        if role not in ("reader","editor","owner"): raise ValueError("invalid role")
        with self.lock,self.db.begin() as c:
            c.execute(delete(grants).where(grants.c.user_id==user,grants.c.library_id==library))
            c.execute(insert(grants).values(user_id=user,library_id=library,role=role))
    def revoke_grant(self,user,library):
        with self.lock,self.db.begin() as c: c.execute(delete(grants).where(grants.c.user_id==user,grants.c.library_id==library))
    def disable(self,user):
        with self.lock,self.db.begin() as c: c.execute(update(users).where(users.c.id==user).values(active=False))
    def login(self,username,password):
        if len(password)>256 or len(username)>128: raise Unauthorized()
        with self.lock,self.db.begin() as c:
            u=c.execute(select(users).where(users.c.username==username)).mappings().one_or_none()
            salt=u["salt"] if u else bytes(16)
            expected=u["password_hash"] if u else bytes(32)
            valid=hmac.compare_digest(self.password_hash(password,salt),expected)
            if not u or not valid or not u["active"]: raise Unauthorized()
            raw=secrets.token_urlsafe(32)
            c.execute(insert(tokens).values(digest=self.token_hash(raw),user_id=u["id"],expires_at=int(self.clock())+self.ttl,revoked=False))
            return raw
    def authenticate(self,raw):
        if not raw or len(raw)>128: raise Unauthorized()
        with self.db.connect() as c:
            row=c.execute(select(tokens.c.user_id).join(users,users.c.id==tokens.c.user_id).where(tokens.c.digest==self.token_hash(raw),tokens.c.revoked==False,tokens.c.expires_at>int(self.clock()),users.c.active==True)).scalar_one_or_none()
        if row is None: raise Unauthorized()
        return row
    def logout(self,raw):
        with self.lock,self.db.begin() as c: c.execute(update(tokens).where(tokens.c.digest==self.token_hash(raw)).values(revoked=True))
    def require(self,user,lib,write=False):
        with self.db.connect() as c:
            role=c.execute(select(grants.c.role).where(grants.c.user_id==user,grants.c.library_id==lib)).scalar_one_or_none()
        if role is None or (write and role=="reader"): raise Denied()
    def document(self,user,key,write=False):
        with self.db.connect() as c: lib=c.execute(select(docs.c.library_id).where(docs.c.id==key)).scalar_one_or_none()
        if lib is None: raise Denied()
        self.require(user,lib,write); return lib
    def group(self,user,key,write=False):
        with self.db.connect() as c: lib=c.execute(select(groups.c.library_id).where(groups.c.id==key)).scalar_one_or_none()
        if lib is None: raise Denied()
        self.require(user,lib,write); return lib
    def upload(self,user,key,write=False):
        with self.db.connect() as c: lib=c.execute(select(sessions.c.library_id).where(sessions.c.id==key,sessions.c.owner==user)).scalar_one_or_none()
        if lib is None: raise Denied()
        self.require(user,lib,write); return lib
    def record(self,actor,action,target,outcome):
        with self.db.begin() as c: c.execute(insert(audit).values(id=uid(),actor=actor,action=action,target=target[:128],outcome=outcome,occurred_at=int(self.clock())))
