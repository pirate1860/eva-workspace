"""Frozen page-level OCR storage."""
from alembic import op
revision="0004_ocr"
down_revision="0003_search"
branch_labels=None
depends_on=None
DDL=['CREATE TABLE ocr_pages (\n\tdocument_id VARCHAR(36) NOT NULL, \n\trevision INTEGER NOT NULL, \n\tsha256 VARCHAR(64) NOT NULL, \n\tlanguage VARCHAR(32) NOT NULL, \n\tpage INTEGER NOT NULL, \n\tengine VARCHAR(64) NOT NULL, \n\tstate VARCHAR(32) NOT NULL, \n\ttext TEXT NOT NULL, \n\tpage_count INTEGER NOT NULL, \n\tPRIMARY KEY (document_id, revision, sha256, language, page)\n)']
def upgrade():
    for stmt in DDL:op.execute(stmt)
def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
