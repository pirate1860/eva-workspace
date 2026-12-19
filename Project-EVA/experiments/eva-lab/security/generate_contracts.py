from pathlib import Path
import sys,json
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/"persistence"),str(base/"transfer")]
from security import users,grants,tokens,audit
from secure_api import create_app
from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql
here=Path(__file__).parent
(here/"migrations").mkdir(exist_ok=True)
(here/"migrations/0003_security.sql").write_text("-- PostgreSQL DDL compiled only; not executed. Apply after 0001 and 0002.\\nBEGIN;\\n".replace("\\n","\n")+''.join(str(CreateTable(t).compile(dialect=postgresql.dialect())).strip()+";\n" for t in [users,grants,tokens,audit])+"COMMIT;\n",encoding="utf-8")
(here/"openapi.json").write_text(json.dumps(create_app(None,None,None).openapi(),indent=2),encoding="utf-8")
