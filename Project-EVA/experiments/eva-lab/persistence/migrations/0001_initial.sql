-- Experimental baseline; apply once to an empty test database.
BEGIN;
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
CREATE TABLE document_versions (
	document_id VARCHAR(36) NOT NULL, 
	number INTEGER NOT NULL, 
	sha256 VARCHAR(64) NOT NULL, 
	PRIMARY KEY (document_id, number), 
	CHECK (number >= 0), 
	FOREIGN KEY(document_id) REFERENCES documents (id), 
	FOREIGN KEY(sha256) REFERENCES storage_objects (sha256)
);
CREATE TABLE placements (
	document_id VARCHAR(36) NOT NULL, 
	group_id VARCHAR(36) NOT NULL, 
	library_id VARCHAR(36) NOT NULL, 
	PRIMARY KEY (document_id, group_id), 
	FOREIGN KEY(document_id, library_id) REFERENCES documents (id, library_id), 
	FOREIGN KEY(group_id, library_id) REFERENCES groups (id, library_id)
);
CREATE INDEX ix_documents_library ON documents (library_id, trashed);
CREATE INDEX ix_versions_blob ON document_versions (sha256);
CREATE INDEX ix_placements_group ON placements (group_id);
COMMIT;
