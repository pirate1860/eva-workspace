-- Candidate DDL; not executed on PostgreSQL.
BEGIN;
CREATE TABLE group_parents (
	group_id VARCHAR(36) NOT NULL, 
	parent_id VARCHAR(36) NOT NULL, 
	library_id VARCHAR(36) NOT NULL, 
	PRIMARY KEY (group_id), 
	FOREIGN KEY(group_id, library_id) REFERENCES groups (id, library_id), 
	FOREIGN KEY(parent_id, library_id) REFERENCES groups (id, library_id), 
	CHECK (group_id <> parent_id)
);
CREATE TABLE document_tags (
	document_id VARCHAR(36) NOT NULL, 
	tag VARCHAR(128) NOT NULL, 
	PRIMARY KEY (document_id, tag), 
	FOREIGN KEY(document_id) REFERENCES documents (id)
);
CREATE TABLE favorites (
	user_id VARCHAR(36) NOT NULL, 
	document_id VARCHAR(36) NOT NULL, 
	PRIMARY KEY (user_id, document_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(document_id) REFERENCES documents (id)
);
CREATE TABLE document_properties (
	document_id VARCHAR(36) NOT NULL, 
	comment VARCHAR(4096) NOT NULL, 
	rating INTEGER NOT NULL, 
	PRIMARY KEY (document_id), 
	CHECK (rating between 0 and 5), 
	FOREIGN KEY(document_id) REFERENCES documents (id)
);
COMMIT;
