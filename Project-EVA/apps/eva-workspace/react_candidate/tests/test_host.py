import sys,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from serve_candidate import candidate
from server import initialize
class Host(unittest.TestCase):
    def test_missing_build(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(RuntimeError):candidate(td,Path(td)/"missing")
    def test_same_origin_fixture(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);data=p/"data";initialize(data,"owner","synthetic-password-123")
            dist=p/"dist";(dist/"assets").mkdir(parents=True);(dist/"index.html").write_text("<html>fixture only</html>");(dist/"assets/test.js").write_text("console.log('fixture')")
            with TestClient(candidate(data,dist)) as c:
                r=c.get("/workspace");self.assertEqual(r.status_code,200);self.assertIn("script-src 'self'",r.headers["content-security-policy"])
                self.assertEqual(c.get("/assets/test.js").status_code,200)
                self.assertEqual(c.get("/libraries").status_code,401)
                self.assertEqual(c.get("/health",headers={"Host":"external.invalid"}).status_code,400)
