BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 0001_core

CREATE TABLE audit_events (
    id VARCHAR(36) NOT NULL, 
    actor VARCHAR(36), 
    action VARCHAR(64) NOT NULL, 
    target VARCHAR(128) NOT NULL, 
    outcome VARCHAR(16) NOT NULL, 
    occurred_at BIGINT NOT NULL, 
    PRIMARY KEY (id)
);

CREATE TABLE libraries (
    id VARCHAR(36) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    PRIMARY KEY (id)
);

CREATE TABLE storage_objects (
    sha256 VARCHAR(64) NOT NULL, 
    size_bytes BIGINT NOT NULL, 
    PRIMARY KEY (sha256), 
    CHECK (size_bytes >= 0)
);

CREATE TABLE users (
    id VARCHAR(36) NOT NULL, 
    username VARCHAR(128) NOT NULL, 
    salt BYTEA NOT NULL, 
    password_hash BYTEA NOT NULL, 
    active BOOLEAN NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (username)
);

CREATE TABLE auth_sessions (
    digest VARCHAR(64) NOT NULL, 
    user_id VARCHAR(36) NOT NULL, 
    expires_at BIGINT NOT NULL, 
    revoked BOOLEAN NOT NULL, 
    PRIMARY KEY (digest), 
    FOREIGN KEY(user_id) REFERENCES users (id)
);

CREATE TABLE documents (
    id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    revision INTEGER NOT NULL, 
    trashed BOOLEAN NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (id, library_id), 
    CHECK (revision >= 0), 
    FOREIGN KEY(library_id) REFERENCES libraries (id)
);

CREATE TABLE groups (
    id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (id, library_id), 
    FOREIGN KEY(library_id) REFERENCES libraries (id)
);

CREATE TABLE library_grants (
    user_id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    role VARCHAR(16) NOT NULL, 
    PRIMARY KEY (user_id, library_id), 
    CHECK (role in ('reader','editor','owner')), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(library_id) REFERENCES libraries (id)
);

CREATE TABLE smart_groups (
    id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    query VARCHAR(2048) NOT NULL, 
    revision INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    CHECK (revision >= 0), 
    FOREIGN KEY(library_id) REFERENCES libraries (id)
);

CREATE TABLE smart_rules (
    id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    query VARCHAR(2048) NOT NULL, 
    action TEXT NOT NULL, 
    revision INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(library_id) REFERENCES libraries (id)
);

CREATE TABLE document_properties (
    document_id VARCHAR(36) NOT NULL, 
    comment VARCHAR(4096) NOT NULL, 
    rating INTEGER NOT NULL, 
    PRIMARY KEY (document_id), 
    CHECK (rating between 0 and 5), 
    FOREIGN KEY(document_id) REFERENCES documents (id)
);

CREATE TABLE document_tags (
    document_id VARCHAR(36) NOT NULL, 
    tag VARCHAR(128) NOT NULL, 
    PRIMARY KEY (document_id, tag), 
    FOREIGN KEY(document_id) REFERENCES documents (id)
);

CREATE TABLE document_versions (
    document_id VARCHAR(36) NOT NULL, 
    number INTEGER NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    PRIMARY KEY (document_id, number), 
    CHECK (number >= 0), 
    FOREIGN KEY(document_id) REFERENCES documents (id), 
    FOREIGN KEY(sha256) REFERENCES storage_objects (sha256)
);

CREATE TABLE favorites (
    user_id VARCHAR(36) NOT NULL, 
    document_id VARCHAR(36) NOT NULL, 
    PRIMARY KEY (user_id, document_id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(document_id) REFERENCES documents (id)
);

CREATE TABLE group_parents (
    group_id VARCHAR(36) NOT NULL, 
    parent_id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    PRIMARY KEY (group_id), 
    FOREIGN KEY(group_id, library_id) REFERENCES groups (id, library_id), 
    FOREIGN KEY(parent_id, library_id) REFERENCES groups (id, library_id), 
    CHECK (group_id <> parent_id)
);

CREATE TABLE placements (
    document_id VARCHAR(36) NOT NULL, 
    group_id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    PRIMARY KEY (document_id, group_id), 
    FOREIGN KEY(document_id, library_id) REFERENCES documents (id, library_id), 
    FOREIGN KEY(group_id, library_id) REFERENCES groups (id, library_id)
);

CREATE TABLE rule_runs (
    id VARCHAR(36) NOT NULL, 
    rule_id VARCHAR(36) NOT NULL, 
    actor VARCHAR(36) NOT NULL, 
    preview_digest VARCHAR(64) NOT NULL, 
    result TEXT, 
    PRIMARY KEY (id), 
    FOREIGN KEY(rule_id) REFERENCES smart_rules (id), 
    FOREIGN KEY(actor) REFERENCES users (id)
);

CREATE TABLE upload_sessions (
    id VARCHAR(36) NOT NULL, 
    owner VARCHAR(128) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    group_id VARCHAR(36) NOT NULL, 
    name VARCHAR(255) NOT NULL, 
    size BIGINT NOT NULL, 
    expected_hash VARCHAR(64) NOT NULL, 
    part_size INTEGER NOT NULL, 
    state VARCHAR(16) NOT NULL, 
    document_id VARCHAR(36), 
    PRIMARY KEY (id), 
    CHECK (size >= 0), 
    CHECK (part_size > 0), 
    CHECK (state in ('OPEN','COMMITTED','ABORTED')), 
    FOREIGN KEY(group_id) REFERENCES groups (id), 
    FOREIGN KEY(document_id) REFERENCES documents (id)
);

CREATE TABLE extracted_content (
    document_id VARCHAR(36) NOT NULL, 
    revision INTEGER NOT NULL, 
    parser_version VARCHAR(16) NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    source_name VARCHAR(255) NOT NULL, 
    mime VARCHAR(128) NOT NULL, 
    state VARCHAR(32) NOT NULL, 
    text TEXT NOT NULL, 
    PRIMARY KEY (document_id, revision, parser_version), 
    FOREIGN KEY(document_id, revision) REFERENCES document_versions (document_id, number)
);

CREATE TABLE pdf_annotations (
    id VARCHAR(36) NOT NULL, 
    document_id VARCHAR(36) NOT NULL, 
    revision INTEGER NOT NULL, 
    page INTEGER NOT NULL, 
    kind VARCHAR(16) NOT NULL, 
    x FLOAT NOT NULL, 
    y FLOAT NOT NULL, 
    w FLOAT NOT NULL, 
    h FLOAT NOT NULL, 
    note TEXT NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(document_id, revision) REFERENCES document_versions (document_id, number), 
    CHECK (page >= 0 AND x >= 0 AND y >= 0 AND w > 0 AND h > 0 AND x+w <= 1 AND y+h <= 1)
);

CREATE TABLE upload_parts (
    session_id VARCHAR(36) NOT NULL, 
    number INTEGER NOT NULL, 
    size INTEGER NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    PRIMARY KEY (session_id, number), 
    CHECK (number >= 0), 
    CHECK (size > 0), 
    FOREIGN KEY(session_id) REFERENCES upload_sessions (id)
);

CREATE INDEX ix_documents_library ON documents (library_id, trashed);

CREATE INDEX ix_versions_blob ON document_versions (sha256);

CREATE INDEX ix_placements_group ON placements (group_id);

INSERT INTO alembic_version (version_num) VALUES ('0001_core') RETURNING alembic_version.version_num;

-- Running upgrade 0001_core -> 0002_jobs

CREATE TABLE persistent_jobs (
    id VARCHAR(36) NOT NULL, 
    dedup_key VARCHAR(128) NOT NULL, 
    kind VARCHAR(64) NOT NULL, 
    payload TEXT NOT NULL, 
    state VARCHAR(16) NOT NULL, 
    priority INTEGER NOT NULL, 
    initial_delay BIGINT NOT NULL, 
    available_at BIGINT NOT NULL, 
    attempt INTEGER NOT NULL, 
    max_attempts INTEGER NOT NULL, 
    lease_until BIGINT, 
    lease_token VARCHAR(36), 
    worker VARCHAR(128), 
    result TEXT, 
    error_code VARCHAR(64), 
    PRIMARY KEY (id), 
    CHECK (state IN ('PENDING','RUNNING','RETRY_WAIT','SUCCEEDED','FAILED','CANCELLED')), 
    CHECK (attempt >= 0 AND attempt <= max_attempts AND max_attempts BETWEEN 1 AND 10), 
    CHECK ((state = 'RUNNING' AND lease_token IS NOT NULL AND lease_until IS NOT NULL AND worker IS NOT NULL) OR (state <> 'RUNNING' AND lease_token IS NULL AND lease_until IS NULL AND worker IS NULL)), 
    UNIQUE (dedup_key)
);

CREATE TABLE persistent_job_events (
    id VARCHAR(36) NOT NULL, 
    job_id VARCHAR(36) NOT NULL, 
    at BIGINT NOT NULL, 
    state VARCHAR(16) NOT NULL, 
    attempt INTEGER NOT NULL, 
    code VARCHAR(64) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(job_id) REFERENCES persistent_jobs (id)
);

CREATE INDEX ix_jobs_lease ON persistent_jobs (state, lease_until);

CREATE INDEX ix_jobs_ready ON persistent_jobs (state, available_at, priority);

CREATE INDEX ix_job_events_job ON persistent_job_events (job_id, at);

UPDATE alembic_version SET version_num='0002_jobs' WHERE alembic_version.version_num = '0001_core';

-- Running upgrade 0002_jobs -> 0003_search

CREATE TABLE search_projection (
    document_id VARCHAR(36) NOT NULL, 
    revision INTEGER NOT NULL, 
    source_name VARCHAR(255) NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    parser_version VARCHAR(16) NOT NULL, 
    index_version VARCHAR(32) NOT NULL, 
    fingerprint VARCHAR(64) NOT NULL, 
    text TEXT NOT NULL, 
    PRIMARY KEY (document_id)
);

CREATE TABLE search_postings (
    document_id VARCHAR(36) NOT NULL, 
    gram VARCHAR(2) NOT NULL, 
    PRIMARY KEY (document_id, gram), 
    FOREIGN KEY(document_id) REFERENCES search_projection (document_id) ON DELETE CASCADE
);

CREATE INDEX ix_search_gram ON search_postings (gram, document_id);

UPDATE alembic_version SET version_num='0003_search' WHERE alembic_version.version_num = '0002_jobs';

-- Running upgrade 0003_search -> 0004_ocr

CREATE TABLE ocr_pages (
    document_id VARCHAR(36) NOT NULL, 
    revision INTEGER NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    language VARCHAR(32) NOT NULL, 
    page INTEGER NOT NULL, 
    engine VARCHAR(64) NOT NULL, 
    state VARCHAR(32) NOT NULL, 
    text TEXT NOT NULL, 
    page_count INTEGER NOT NULL, 
    PRIMARY KEY (document_id, revision, sha256, language, page)
);

UPDATE alembic_version SET version_num='0004_ocr' WHERE alembic_version.version_num = '0003_search';

-- Running upgrade 0004_ocr -> 0005_external

CREATE TABLE external_roots (
    id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    path TEXT NOT NULL, 
    device BIGINT NOT NULL, 
    inode BIGINT NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (library_id, path)
);

CREATE TABLE external_files (
    id VARCHAR(36) NOT NULL, 
    root_id VARCHAR(36) NOT NULL, 
    relative_path TEXT NOT NULL, 
    device BIGINT NOT NULL, 
    inode BIGINT NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    size BIGINT NOT NULL, 
    mtime_ns BIGINT NOT NULL, 
    state VARCHAR(16) NOT NULL, 
    revision INTEGER NOT NULL, 
    text TEXT NOT NULL, 
    extraction_state VARCHAR(32) NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (root_id, relative_path), 
    FOREIGN KEY(root_id) REFERENCES external_roots (id)
);

UPDATE alembic_version SET version_num='0005_external' WHERE alembic_version.version_num = '0004_ocr';

-- Running upgrade 0005_external -> 0006_documents

CREATE TABLE custom_fields (
    id VARCHAR(36) NOT NULL, 
    library_id VARCHAR(36) NOT NULL, 
    name VARCHAR(128) NOT NULL, 
    kind VARCHAR(16) NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (library_id, name)
);

CREATE TABLE named_versions (
    document_id VARCHAR(36) NOT NULL, 
    revision INTEGER NOT NULL, 
    name VARCHAR(128) NOT NULL, 
    note TEXT NOT NULL, 
    PRIMARY KEY (document_id, revision)
);

CREATE TABLE custom_values (
    document_id VARCHAR(36) NOT NULL, 
    field_id VARCHAR(36) NOT NULL, 
    value TEXT, 
    generation INTEGER NOT NULL, 
    PRIMARY KEY (document_id, field_id), 
    FOREIGN KEY(field_id) REFERENCES custom_fields (id)
);

UPDATE alembic_version SET version_num='0006_documents' WHERE alembic_version.version_num = '0005_external';

COMMIT;

