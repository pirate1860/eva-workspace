import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class WorkspaceAlpha(unittest.TestCase):
 def test_create_group_and_tags_contract(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
   with TestClient(make_app(path,start_worker=False)) as c:
    h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    res=c.post(f"/libraries/{lib}/groups",headers=h,json={"name":"Alpha","parent_id":a})
    self.assertEqual(res.status_code,201,res.text);key=res.json()["id"]
    tree=c.get(f"/libraries/{lib}/tree",headers=h).json()
    self.assertTrue(any(x["id"]==key and x["parent_id"]==a for x in tree))
    self.assertEqual(c.get(f"/groups/{key}/documents",headers=h).json(),[])
    res=c.put(f"/documents/{d}/tags",headers=h,json={"tags":["知识管理","EVA"]})
    self.assertEqual(res.status_code,200,res.text)
    self.assertEqual(set(c.get(f"/documents/{d}/organization",headers=h).json()["tags"]),{"知识管理","EVA"})
    sec=c.app.state.sec;reader=sec.add_user("reader","synthetic-reader-123");sec.grant(reader,lib,"reader")
    rh={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"reader","password":"synthetic-reader-123"}).json()["access_token"]}
    self.assertEqual(c.post(f"/libraries/{lib}/groups",headers=rh,json={"name":"Denied","parent_id":a}).status_code,404)
    self.assertEqual(c.put(f"/documents/{d}/tags",headers=rh,json={"tags":[]}).status_code,404)
