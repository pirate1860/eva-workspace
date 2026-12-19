import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from automation import actor_scope
from test_pdf_engine import fixture
class WorkspaceAlphaR05(unittest.TestCase):
 def test_pdf_annotations_jobs_restore(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
   with TestClient(make_app(path,start_worker=False,parser_mode="process")) as c:
    h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    def req(method,url,body=None,status=200):
     res=c.request(method,url,json=body,headers=h);self.assertEqual(res.status_code,status,res.text);return res.json()
    with actor_scope(u):key=c.app.state.repo.create(lib,a,"reader.pdf",fixture())
    base=f"/documents/{key}";pdf=base+"/pdf";system=f"/system/documents/{key}"
    mark=req("POST",pdf+"/annotations",{"expected_revision":0,"page":0,"kind":"highlight","x":.1,"y":.1,"w":.2,"h":.05,"note":"重点"},201)
    self.assertEqual(req("GET",pdf+"/annotations?revision=0")[0]["note"],"重点")
    req("DELETE",pdf+"/annotations/"+mark["id"]+"?revision=1",status=409)
    req("DELETE",pdf+"/annotations/"+mark["id"]+"?revision=0")
    self.assertEqual(req("GET",pdf+"/annotations?revision=0"),[])
    job=req("POST",system+"/ocr")["id"]
    self.assertIn(job,[j["id"] for j in req("GET",system+"/jobs")["results"]])
    for _ in range(10):
     if work_once(c.app) is None:break
    self.assertEqual(next(j for j in req("GET",system+"/jobs")["results"] if j["id"]==job)["state"],"SUCCEEDED")
    req("DELETE",base+f"/placements/{a}")
    self.assertTrue(req("GET",base+"/details")["document"]["trashed"])
    req("POST",base+"/restore",{"group_id":b})
    detail=req("GET",base+"/details")
    self.assertFalse(detail["document"]["trashed"])
    self.assertEqual({g["id"] for g in detail["placements"]},{b})
    self.assertEqual(detail["document"]["id"],key)
