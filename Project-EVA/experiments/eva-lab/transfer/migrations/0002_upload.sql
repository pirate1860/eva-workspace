-- Apply after persistence 0001; compiled, not executed on PostgreSQL.
BEGIN;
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
COMMIT;
