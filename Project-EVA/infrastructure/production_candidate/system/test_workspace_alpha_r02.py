import unittest,tempfile,hashlib
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
class WorkspaceAlphaR02(unittest.TestCase):
 def test_import_properties_favorite(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
   with TestClient(make_app(path,start_worker=False)) as c:
    h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
    data="知识管理 EVA".encode();digest=hashlib.sha256(data).hexdigest()
    res=c.post("/uploads",headers=h,json={"library_id":lib,"group_id":a,"name":"导入.txt","size":len(data),"sha256":digest,"part_size":1024*1024})
    self.assertIn(res.status_code,(200,201),res.text);up=res.json()["id"]
    res=c.put(f"/uploads/{up}/parts/0",headers={**h,"X-Content-SHA256":digest,"Content-Type":"application/octet-stream"},content=data)
    self.assertIn(res.status_code,(200,201),res.text)
    res=c.post(f"/uploads/{up}/complete",headers=h)
    self.assertIn(res.status_code,(200,201),res.text);key=res.json()["document_id"]
    self.assertIn(key,[x["id"] for x in c.get(f"/groups/{a}/documents",headers=h).json()])
    self.assertEqual(c.get(f"/documents/{key}",headers=h).json()["text"],data.decode())
    self.assertEqual(c.put(f"/documents/{key}/properties",headers=h,json={"comment":"中文备注","rating":4}).status_code,200)
    self.assertEqual(c.put(f"/documents/{key}/favorite",headers=h,json={"favorite":True}).status_code,200)
    org=c.get(f"/documents/{key}/organization",headers=h).json()
    self.assertEqual((org["comment"],org["rating"],org["favorite"]),("中文备注",4,True))
    sec=c.app.state.sec;reader=sec.add_user("reader","synthetic-reader-123");sec.grant(reader,lib,"reader")
    rh={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"reader","password":"synthetic-reader-123"}).json()["access_token"]}
    self.assertEqual(c.put(f"/documents/{key}/properties",headers=rh,json={"comment":"no","rating":0}).status_code,404)
    self.assertEqual(c.put(f"/documents/{key}/favorite",headers=rh,json={"favorite":True}).status_code,200)
    self.assertTrue(c.get(f"/documents/{key}/organization",headers=rh).json()["favorite"])
    self.assertEqual(c.put(f"/documents/{key}/favorite",headers=h,json={"favorite":False}).status_code,200)
    self.assertTrue(c.get(f"/documents/{key}/organization",headers=rh).json()["favorite"])
