-- Candidate DDL; not executed on PostgreSQL.
BEGIN;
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
COMMIT;
