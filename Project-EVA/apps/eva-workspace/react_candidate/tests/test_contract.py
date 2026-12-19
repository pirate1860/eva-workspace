import sys,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"eva-server/integration"))
# parents[3] is apps; preserve actual integration import path
from server import initialize,build
class Contract(unittest.TestCase):
    def test_workspace_contract(self):
        with tempfile.TemporaryDirectory() as td:
            _,lib,a,b,d=initialize(td,"owner","synthetic-password-123")
            with TestClient(build(td)) as c:
                token=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]
                h={"Authorization":"Bearer "+token}
                def get(url):
                    r=c.get(url,headers=h);self.assertEqual(r.status_code,200,r.text);return r.json()
                self.assertTrue({"id","name","role"}<=get("/libraries")[0].keys())
                self.assertTrue({"id","name","parent_id"}<=get(f"/libraries/{lib}/tree")[0].keys())
                self.assertIsInstance(get(f"/libraries/{lib}/smart-groups"),list)
                self.assertTrue({"id","name","revision"}<=get(f"/groups/{b}/documents")[0].keys())
                self.assertTrue({"document","placements","versions"}<=get(f"/documents/{d}/details").keys())
                self.assertTrue({"tags","favorite","comment","rating"}<=get(f"/documents/{d}/organization").keys())
                self.assertIn("text",get(f"/documents/{d}"))
                r=c.post("/search",headers=h,json={"library_id":lib,"query":"name:EVA","limit":100})
                self.assertEqual(r.status_code,200,r.text);self.assertTrue({"results","total","body_unavailable"}<=r.json().keys())
                for path in ("favorites","trash"):self.assertIsInstance(get(f"/libraries/{lib}/{path}"),list)
                r=c.put(f"/documents/{d}/content",headers=h,json={"text":"updated","expected_revision":0})
                self.assertEqual(r.status_code,200,r.text);self.assertEqual(get(f"/documents/{d}/details")["document"]["revision"],1)
                self.assertEqual(c.post("/auth/logout",headers=h).status_code,200)
                self.assertEqual(c.get("/libraries",headers=h).status_code,401)
