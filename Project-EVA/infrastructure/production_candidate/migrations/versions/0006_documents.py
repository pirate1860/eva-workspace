"""Frozen advanced document tables."""
from alembic import op
revision="0006_documents"
down_revision="0005_external"
branch_labels=None
depends_on=None
DDL=['CREATE TABLE custom_fields (\n\tid VARCHAR(36) NOT NULL, \n\tlibrary_id VARCHAR(36) NOT NULL, \n\tname VARCHAR(128) NOT NULL, \n\tkind VARCHAR(16) NOT NULL, \n\tPRIMARY KEY (id), \n\tUNIQUE (library_id, name)\n)', 'CREATE TABLE named_versions (\n\tdocument_id VARCHAR(36) NOT NULL, \n\trevision INTEGER NOT NULL, \n\tname VARCHAR(128) NOT NULL, \n\tnote TEXT NOT NULL, \n\tPRIMARY KEY (document_id, revision)\n)', 'CREATE TABLE custom_values (\n\tdocument_id VARCHAR(36) NOT NULL, \n\tfield_id VARCHAR(36) NOT NULL, \n\tvalue TEXT, \n\tgeneration INTEGER NOT NULL, \n\tPRIMARY KEY (document_id, field_id), \n\tFOREIGN KEY(field_id) REFERENCES custom_fields (id)\n)']
def upgrade():
    for stmt in DDL:op.execute(stmt)
def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
