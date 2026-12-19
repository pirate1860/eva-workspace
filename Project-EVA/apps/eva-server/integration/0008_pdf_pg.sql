-- Candidate DDL; not executed on PostgreSQL.
BEGIN;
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
COMMIT;
