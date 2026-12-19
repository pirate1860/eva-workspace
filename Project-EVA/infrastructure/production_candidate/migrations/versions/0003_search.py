"""Frozen normalized body index candidate."""
from alembic import op
revision="0003_search"
down_revision="0002_jobs"
branch_labels=None
depends_on=None
DDL=['CREATE TABLE search_projection (\n\tdocument_id VARCHAR(36) NOT NULL, \n\trevision INTEGER NOT NULL, \n\tsource_name VARCHAR(255) NOT NULL, \n\tsha256 VARCHAR(64) NOT NULL, \n\tparser_version VARCHAR(16) NOT NULL, \n\tindex_version VARCHAR(32) NOT NULL, \n\tfingerprint VARCHAR(64) NOT NULL, \n\ttext TEXT NOT NULL, \n\tPRIMARY KEY (document_id)\n)', 'CREATE TABLE search_postings (\n\tdocument_id VARCHAR(36) NOT NULL, \n\tgram VARCHAR(2) NOT NULL, \n\tPRIMARY KEY (document_id, gram), \n\tFOREIGN KEY(document_id) REFERENCES search_projection (document_id) ON DELETE CASCADE\n)', 'CREATE INDEX ix_search_gram ON search_postings (gram, document_id)']
def upgrade():
    for stmt in DDL:op.execute(stmt)
def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
