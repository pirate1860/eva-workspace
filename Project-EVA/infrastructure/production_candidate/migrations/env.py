from alembic import context
from sqlalchemy import create_engine,pool
import os
from sqlalchemy.engine import make_url
url=make_url(os.environ["EVA_PG_URL"])
if url.drivername!="postgresql+psycopg":raise ValueError("PostgreSQL psycopg3 URL required")
if context.is_offline_mode():
    context.configure(url=url,dialect_name="postgresql",literal_binds=True)
    with context.begin_transaction():context.run_migrations()
elif context.config.attributes.get("connection") is not None:
    context.configure(connection=context.config.attributes["connection"],transactional_ddl=True)
    with context.begin_transaction():context.run_migrations()
else:
    engine=create_engine(url,poolclass=pool.NullPool)
    try:
        with engine.connect() as conn:
            context.configure(connection=conn,transactional_ddl=True)
            with context.begin_transaction():context.run_migrations()
    finally:engine.dispose()
