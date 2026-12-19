-- PostgreSQL DDL compiled only; not executed. Apply after 0001 and 0002.
BEGIN;
CREATE TABLE users (
	id VARCHAR(36) NOT NULL, 
	username VARCHAR(128) NOT NULL, 
	salt BYTEA NOT NULL, 
	password_hash BYTEA NOT NULL, 
	active BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (username)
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
CREATE TABLE auth_sessions (
	digest VARCHAR(64) NOT NULL, 
	user_id VARCHAR(36) NOT NULL, 
	expires_at BIGINT NOT NULL, 
	revoked BOOLEAN NOT NULL, 
	PRIMARY KEY (digest), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE TABLE audit_events (
	id VARCHAR(36) NOT NULL, 
	actor VARCHAR(36), 
	action VARCHAR(64) NOT NULL, 
	target VARCHAR(128) NOT NULL, 
	outcome VARCHAR(16) NOT NULL, 
	occurred_at BIGINT NOT NULL, 
	PRIMARY KEY (id)
);
COMMIT;
