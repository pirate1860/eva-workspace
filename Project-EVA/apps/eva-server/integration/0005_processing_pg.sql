-- Candidate DDL; not executed on PostgreSQL.
BEGIN;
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
COMMIT;
