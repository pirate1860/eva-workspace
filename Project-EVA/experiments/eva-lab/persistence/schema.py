"""Portable SQLAlchemy schema; PostgreSQL is target, SQLite is test surrogate."""
from sqlalchemy import (MetaData, Table, Column, String, Integer, BigInteger, Boolean,
    ForeignKey, ForeignKeyConstraint, UniqueConstraint, CheckConstraint, Index)
metadata=MetaData()
libraries=Table("libraries",metadata,Column("id",String(36),primary_key=True),Column("name",String(255),nullable=False))
groups=Table("groups",metadata,Column("id",String(36),primary_key=True),Column("library_id",String(36),ForeignKey("libraries.id"),nullable=False),Column("name",String(255),nullable=False),UniqueConstraint("id","library_id"))
blobs=Table("storage_objects",metadata,Column("sha256",String(64),primary_key=True),Column("size_bytes",BigInteger,nullable=False),CheckConstraint("size_bytes >= 0"))
docs=Table("documents",metadata,Column("id",String(36),primary_key=True),Column("library_id",String(36),ForeignKey("libraries.id"),nullable=False),Column("name",String(255),nullable=False),Column("revision",Integer,nullable=False),Column("trashed",Boolean,nullable=False),UniqueConstraint("id","library_id"),CheckConstraint("revision >= 0"))
placements=Table("placements",metadata,Column("document_id",String(36),primary_key=True),Column("group_id",String(36),primary_key=True),Column("library_id",String(36),nullable=False),ForeignKeyConstraint(["document_id","library_id"],["documents.id","documents.library_id"]),ForeignKeyConstraint(["group_id","library_id"],["groups.id","groups.library_id"]))
versions=Table("document_versions",metadata,Column("document_id",String(36),ForeignKey("documents.id"),primary_key=True),Column("number",Integer,primary_key=True),Column("sha256",String(64),ForeignKey("storage_objects.sha256"),nullable=False),CheckConstraint("number >= 0"))
Index("ix_placements_group",placements.c.group_id)
Index("ix_versions_blob",versions.c.sha256)
Index("ix_documents_library",docs.c.library_id,docs.c.trashed)
