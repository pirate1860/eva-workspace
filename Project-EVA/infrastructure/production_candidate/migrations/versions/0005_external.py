"""Frozen external file registry."""
from alembic import op
revision="0005_external"
down_revision="0004_ocr"
branch_labels=None
depends_on=None
DDL=['CREATE TABLE external_roots (\n\tid VARCHAR(36) NOT NULL, \n\tlibrary_id VARCHAR(36) NOT NULL, \n\tpath TEXT NOT NULL, \n\tdevice BIGINT NOT NULL, \n\tinode BIGINT NOT NULL, \n\tPRIMARY KEY (id), \n\tUNIQUE (library_id, path)\n)', 'CREATE TABLE external_files (\n\tid VARCHAR(36) NOT NULL, \n\troot_id VARCHAR(36) NOT NULL, \n\trelative_path TEXT NOT NULL, \n\tdevice BIGINT NOT NULL, \n\tinode BIGINT NOT NULL, \n\tsha256 VARCHAR(64) NOT NULL, \n\tsize BIGINT NOT NULL, \n\tmtime_ns BIGINT NOT NULL, \n\tstate VARCHAR(16) NOT NULL, \n\trevision INTEGER NOT NULL, \n\ttext TEXT NOT NULL, \n\textraction_state VARCHAR(32) NOT NULL, \n\tPRIMARY KEY (id), \n\tUNIQUE (root_id, relative_path), \n\tFOREIGN KEY(root_id) REFERENCES external_roots (id)\n)']
def upgrade():
    for stmt in DDL:op.execute(stmt)
def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
