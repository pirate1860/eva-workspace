"""Frozen persistent queue schema."""
from alembic import op
revision="0002_jobs"
down_revision="0001_core"
branch_labels=None
depends_on=None
DDL=["CREATE TABLE persistent_jobs (\n\tid VARCHAR(36) NOT NULL, \n\tdedup_key VARCHAR(128) NOT NULL, \n\tkind VARCHAR(64) NOT NULL, \n\tpayload TEXT NOT NULL, \n\tstate VARCHAR(16) NOT NULL, \n\tpriority INTEGER NOT NULL, \n\tinitial_delay BIGINT NOT NULL, \n\tavailable_at BIGINT NOT NULL, \n\tattempt INTEGER NOT NULL, \n\tmax_attempts INTEGER NOT NULL, \n\tlease_until BIGINT, \n\tlease_token VARCHAR(36), \n\tworker VARCHAR(128), \n\tresult TEXT, \n\terror_code VARCHAR(64), \n\tPRIMARY KEY (id), \n\tCHECK (state IN ('PENDING','RUNNING','RETRY_WAIT','SUCCEEDED','FAILED','CANCELLED')), \n\tCHECK (attempt >= 0 AND attempt <= max_attempts AND max_attempts BETWEEN 1 AND 10), \n\tCHECK ((state = 'RUNNING' AND lease_token IS NOT NULL AND lease_until IS NOT NULL AND worker IS NOT NULL) OR (state <> 'RUNNING' AND lease_token IS NULL AND lease_until IS NULL AND worker IS NULL)), \n\tUNIQUE (dedup_key)\n)", 'CREATE TABLE persistent_job_events (\n\tid VARCHAR(36) NOT NULL, \n\tjob_id VARCHAR(36) NOT NULL, \n\tat BIGINT NOT NULL, \n\tstate VARCHAR(16) NOT NULL, \n\tattempt INTEGER NOT NULL, \n\tcode VARCHAR(64) NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(job_id) REFERENCES persistent_jobs (id)\n)', 'CREATE INDEX ix_jobs_lease ON persistent_jobs (state, lease_until)', 'CREATE INDEX ix_jobs_ready ON persistent_jobs (state, available_at, priority)', 'CREATE INDEX ix_job_events_job ON persistent_job_events (job_id, at)']
def upgrade():
    for stmt in DDL:op.execute(stmt)
def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
