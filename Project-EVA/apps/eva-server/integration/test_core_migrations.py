import unittest,tempfile,sqlite3
from pathlib import Path
from contextlib import closing
from server import initialize,build
from schema_version import upgrade,adopt
from schema import metadata
from maintenance import inventory
class Migrations(unittest.TestCase):
    def test_all_supported_sources(self):
        additions={2:["document_properties","favorites","document_tags","group_parents"],3:["extracted_content"],4:["smart_groups"],5:["rule_runs","smart_rules"],6:["pdf_annotations"]}
        for version in range(6):
            with self.subTest(version=version),tempfile.TemporaryDirectory() as td:
                _,lib,a,b,d=initialize(td,"owner","synthetic-password-123")
                with closing(sqlite3.connect(Path(td)/"eva.sqlite")) as c,c:
                    for v in sorted(additions,reverse=True):
                        if v>version:
                            for name in additions[v]:c.execute("DROP TABLE "+name)
                    c.execute(f"PRAGMA user_version={version}")
                (adopt if version==0 else upgrade)(td,metadata)
                self.assertTrue(inventory(td)["ok"])
                app=build(td)
                try:
                    with closing(sqlite3.connect(Path(td)/"eva.sqlite")) as c:
                        self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0],6)
                        self.assertEqual(c.execute("SELECT name FROM documents WHERE id=?",(d,)).fetchone()[0],"欢迎使用 EVA.md")
                finally:app.state.db.dispose()
