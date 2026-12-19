from contextlib import closing
"""Schema baseline identification. No automatic upgrade of unknown databases."""
import sqlite3
from pathlib import Path
VERSION=6
def gate(path,metadata):
    f=Path(path)/"eva.sqlite"
    if not f.exists(): return
    with closing(sqlite3.connect(f)) as c, c:
        v=c.execute("PRAGMA user_version").fetchone()[0]
        if v!=VERSION: raise ValueError("unknown or legacy schema; run offline adopt after backup")
        validate(c,metadata)
def validate(c,metadata,exclude=frozenset()):
    actual={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    if actual!=set(metadata.tables)-exclude: raise ValueError("schema table set mismatch")
    for name,t in metadata.tables.items():
        if name in exclude:continue
        # names come from trusted model metadata.
        cols={r[1] for r in c.execute('PRAGMA table_info("'+name+'")')}
        if cols!=set(t.columns.keys()): raise ValueError("column set mismatch: "+name)
        pk=[r[1] for r in sorted(c.execute('PRAGMA table_info("'+name+'")').fetchall(),key=lambda r:r[5]) if r[5]]
        if pk!=[x.name for x in t.primary_key.columns]: raise ValueError("primary key mismatch: "+name)
def stamp(path,metadata):
    with closing(sqlite3.connect(Path(path)/"eva.sqlite")) as c, c:
        validate(c,metadata)
        c.execute("PRAGMA user_version=6")
def adopt(path,metadata):
    from maintenance import inventory
    path=Path(path)
    with closing(sqlite3.connect(path/"eva.sqlite")) as c, c:
        if c.execute("PRAGMA user_version").fetchone()[0]!=0: raise ValueError("not legacy schema")
        from organization import TABLES as ORG
        from processing import TABLES as PROC
        from smart_groups import TABLES as SMART
        from smart_rules import TABLES as RULE
        from pdf_engine import TABLES as PDF
        validate(c,metadata,exclude={t.name for t in ORG+PROC+SMART+RULE+PDF})
    if not inventory(path)["ok"]: raise ValueError("integrity check failed")
    upgrade(path,metadata,legacy=True)

def upgrade(path,metadata,legacy=False):
    from organization import TABLES as ORG
    from processing import TABLES as PROC
    from smart_groups import TABLES as SMART
    from smart_rules import TABLES as RULE
    from pdf_engine import TABLES as PDF
    from maintenance import inventory
    from sqlalchemy.schema import CreateTable
    from sqlalchemy.dialects import sqlite
    path=Path(path)
    if not inventory(path)["ok"]:raise ValueError("integrity check failed")
    with closing(sqlite3.connect(path/"eva.sqlite")) as c,c:
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("BEGIN IMMEDIATE")
        v=c.execute("PRAGMA user_version").fetchone()[0]
        if v not in ((0,) if legacy else (1,2,3,4,5)):raise ValueError("unsupported source schema")
        tables=(ORG if v<2 else [])+(PROC if v<3 else [])+(SMART if v<4 else [])+(RULE if v<5 else [])+PDF
        validate(c,metadata,exclude={t.name for t in tables})
        for t in tables:c.execute(str(CreateTable(t).compile(dialect=sqlite.dialect())))
        validate(c,metadata)
        c.execute("PRAGMA user_version=6")
