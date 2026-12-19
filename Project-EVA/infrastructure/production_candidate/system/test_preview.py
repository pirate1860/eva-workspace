"""Product preview acceptance through actual ASGI, SQLite, and local CAS."""
import unittest,tempfile,hashlib,shutil,sys
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from system_backup import save,recover
from system_integrity import check
class Preview(unittest.TestCase):
    def test_full_product_workflow(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
            def login(c):
                r=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
                self.assertEqual(r.status_code,200,r.text);return {"Authorization":"Bearer "+r.json()["access_token"]}
            def drain(app):
                for _ in range(30):
                    if work_once(app) is None:return
                self.fail("queue did not drain")
            app=make_app(path,automation=True,start_worker=False)
            with TestClient(app) as c:
                h=login(c)
                def req(m,url,body=None,code=200):
                    r=c.request(m,url,headers=h,json=body);self.assertEqual(r.status_code,code,r.text);return r.json()
                data="数据库索引 PostgreSQL 查询优化".encode()
                sha=lambda x:hashlib.sha256(x).hexdigest()
                sid=req("POST","/uploads",{"library_id":lib,"group_id":a,"name":"research.md","size":len(data),"sha256":sha(data),"part_size":1024},201)["id"]
                r=c.put(f"/uploads/{sid}/parts/0",headers={**h,"X-Content-SHA256":sha(data)},content=data);self.assertEqual(r.status_code,200,r.text)
                k=req("POST",f"/uploads/{sid}/complete")["document_id"]
                self.assertEqual(req("POST",f"/uploads/{sid}/complete")["document_id"],k)
                other=req("POST","/documents",{"library_id":lib,"group_id":b,"name":"related.md","text":data.decode()},201)["id"]
                drain(app)
                self.assertEqual(req("POST","/system/search",{"library_id":lib,"query":"body:数据库索引"})["total"],2)
                self.assertEqual(req("GET",f"/documents/{k}/intelligence")["related"][0]["id"],other)
                req("POST",f"/documents/{k}/replicate",{"group_id":b})
                self.assertEqual(len(req("GET",f"/documents/{k}/details")["placements"]),2)
                g=req("POST",f"/libraries/{lib}/smart-groups",{"name":"Reviewed","query":"tag:已整理"},201)["id"]
                rule=req("POST",f"/libraries/{lib}/rules",{"name":"Review","query":"body:数据库索引","action":{"kind":"add_tag","value":"已整理"}},201)["id"]
                plan=req("POST",f"/rules/{rule}/preview");receipt={x:plan[x] for x in ("run_id","preview_digest")}
                self.assertEqual(req("POST",f"/rules/{rule}/execute",receipt)["changed"],2)
                self.assertEqual(req("GET",f"/smart-groups/{g}/results")["total"],2)
                f=req("POST",f"/system/libraries/{lib}/fields",{"name":"Reviewed","kind":"boolean"})["id"]
                batch={"document_ids":[k,other],"value":True};plan=req("POST",f"/system/fields/{f}/preview",batch)
                self.assertEqual(req("POST",f"/system/fields/{f}/apply",{**batch,"digest":plan["digest"]})["changed"],2)
                req("PUT",f"/system/documents/{k}/versions/0/label",{"name":"Original"})
                req("PUT",f"/documents/{k}/content",{"expected_revision":0,"text":"园艺花卉"});drain(app)
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],1)
                req("POST",f"/system/documents/{k}/versions/0/restore",{"expected_revision":1});drain(app)
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],2)
                self.assertEqual(c.get(f"/documents/{k}/content",headers=h).content,data)
                self.assertEqual(req("GET",f"/system/documents/{k}/index-integrity")["state"],"VALID")
                req("DELETE",f"/documents/{k}/placements/{a}");req("DELETE",f"/documents/{k}/placements/{b}")
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],1)
                req("POST",f"/documents/{k}/restore",{"group_id":a});drain(app)
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],2)
                self.assertTrue(all(x["state"]=="SUCCEEDED" for x in req("GET",f"/system/documents/{k}/jobs")["results"]))
            self.assertTrue(check(path)["ok"])
            snap=Path(td)/"backup";dest=Path(td)/"restored";save(path,snap);recover(snap,dest)
            self.assertTrue(check(dest)["ok"])
            with TestClient(make_app(dest)) as c:
                self.assertEqual(c.get("/libraries",headers=h).status_code,401);h=login(c)
                self.assertEqual(req("GET",f"/system/documents/{k}/fields")[f],True)
                self.assertEqual(req("GET",f"/system/documents/{k}/versions")[0]["name"],"Original")
                self.assertEqual(req("GET",f"/smart-groups/{g}/results")["total"],2)
                self.assertEqual(req("POST","/system/search",{"library_id":lib,"query":"body:数据库索引"})["total"],2)
                self.assertEqual(c.get(f"/documents/{k}/content",headers=h).content,data)
