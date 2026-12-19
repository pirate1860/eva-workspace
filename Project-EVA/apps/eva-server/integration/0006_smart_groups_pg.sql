-- Candidate DDL; not executed on PostgreSQL.
BEGIN;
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
COMMIT;
