import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class WorkspaceAlphaR04(unittest.TestCase):
 def test_placement_identity_and_trash(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
   with TestClient(make_app(path,start_worker=False)) as c:
    h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    def req(method,url,body=None,status=200):
     res=c.request(method,url,json=body,headers=h);self.assertEqual(res.status_code,status,res.text);return res.json()
    key=req("POST","/documents",{"library_id":lib,"group_id":a,"name":"identity.txt","text":"original"},201)["id"]
    base=f"/documents/{key}"
    req("POST",base+"/replicate",{"group_id":b})
    self.assertEqual({g["id"] for g in req("GET",base+"/details")["placements"]},{a,b})
    copy=req("POST",base+"/duplicate",{"group_id":b},201)["id"]
    self.assertNotEqual(copy,key)
    req("PUT",base+"/content",{"text":"changed","expected_revision":0})
    self.assertEqual(req("GET",f"/documents/{copy}")["text"],"original")
    self.assertEqual(req("GET",base)["text"],"changed")
    third=req("POST",f"/libraries/{lib}/groups",{"name":"Third","parent_id":None},201)["id"]
    req("POST",base+"/move",{"source_group_id":a,"target_group_id":third})
    self.assertEqual({g["id"] for g in req("GET",base+"/details")["placements"]},{b,third})
    req("DELETE",base+f"/placements/{third}")
    self.assertFalse(req("GET",base+"/details")["document"]["trashed"])
    req("DELETE",base+f"/placements/{b}")
    self.assertTrue(req("GET",base+"/details")["document"]["trashed"])
    self.assertFalse(req("GET",f"/documents/{copy}/details")["document"]["trashed"])
    self.assertIn(key,[x["id"] for x in req("GET",f"/libraries/{lib}/trash")])
