import sys,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"apps/eva-workspace/react_candidate"))
from serve_system_candidate import candidate
class UnifiedHost(unittest.TestCase):
    def test_missing_build(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(RuntimeError):candidate(td,Path(td)/"missing")
    def test_unified_fixture(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);data=p/"data";u,lib,a,b,d=init(data,"owner","synthetic-password-123")
            dist=p/"dist";(dist/"assets").mkdir(parents=True);(dist/"index.html").write_text("<html>synthetic fixture</html>");(dist/"assets/test.js").write_text("void 0")
            with TestClient(candidate(data,dist)) as c:
                r=c.get("/react-workspace");self.assertEqual(r.status_code,200);self.assertIn("script-src 'self'",r.headers["content-security-policy"]);self.assertEqual(r.headers["cache-control"],"no-store")
                self.assertEqual(c.get("/assets/test.js").status_code,200)
                self.assertIn("CORE EDITION",c.get("/workspace").text)
                self.assertEqual(c.get("/libraries").status_code,401)
                r=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"});self.assertEqual(r.status_code,200)
                h={"Authorization":"Bearer "+r.json()["access_token"]}
                self.assertEqual(c.get(f"/system/libraries/{lib}/fields",headers=h).status_code,200)
                self.assertEqual(c.get("/react-workspace",headers={"Host":"external.invalid"}).status_code,400)
                self.assertEqual(c.get("/assets/nonexistent.js").status_code,404)
