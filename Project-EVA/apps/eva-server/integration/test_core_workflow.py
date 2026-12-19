import unittest,tempfile,hashlib
from pathlib import Path
from fastapi.testclient import TestClient
from server import initialize,build
from maintenance import backup,restore,inventory
from test_pdf_engine import fixture
class CoreWorkflow(unittest.TestCase):
    def test_full_lifecycle(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"data";_,lib,a,b,_=initialize(path,"owner","synthetic-password-123")
            def login(c):
                r=c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
                self.assertEqual(r.status_code,200);return {"Authorization":"Bearer "+r.json()["access_token"]}
            with TestClient(build(path)) as c:
                h=login(c)
                def req(m,url,body=None,expected=200):
                    r=c.request(m,url,headers=h,json=body);self.assertEqual(r.status_code,expected,r.text);return r.json()
                def upload(name,data):
                    sha=lambda x:hashlib.sha256(x).hexdigest()
                    sid=req("POST","/uploads",{"library_id":lib,"group_id":a,"name":name,"size":len(data),"sha256":sha(data),"part_size":1024},201)["id"]
                    for n,i in enumerate(range(0,len(data),1024)):
                        part=data[i:i+1024];r=c.put(f"/uploads/{sid}/parts/{n}",headers={**h,"X-Content-SHA256":sha(part)},content=part);self.assertEqual(r.status_code,200,r.text)
                    return req("POST",f"/uploads/{sid}/complete")["document_id"]
                k=upload("core.md","数据库索引 PostgreSQL 查询优化".encode())
                other=req("POST","/documents",{"library_id":lib,"group_id":b,"name":"reference.md","text":"数据库索引 PostgreSQL 查询优化"},201)["id"]
                for d in [k,other]:self.assertEqual(req("POST",f"/documents/{d}/extraction")["state"],"READY")
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],2)
                self.assertEqual(req("GET",f"/documents/{k}/intelligence")["related"][0]["id"],other)
                g=req("POST",f"/libraries/{lib}/smart-groups",{"name":"整理","query":"tag:已整理"},201)["id"]
                self.assertEqual(req("GET",f"/smart-groups/{g}/results")["total"],0)
                rule=req("POST",f"/libraries/{lib}/rules",{"name":"整理","query":"body:数据库索引","action":{"kind":"add_tag","value":"已整理"}},201)["id"]
                plan=req("POST",f"/rules/{rule}/preview");payload={x:plan[x] for x in ("run_id","preview_digest")}
                self.assertEqual(req("POST",f"/rules/{rule}/execute",payload)["changed"],2)
                self.assertEqual(req("GET",f"/smart-groups/{g}/results")["total"],2)
                pdf=upload("core.pdf",fixture())
                self.assertEqual(req("GET",f"/documents/{pdf}/pdf")["pages"],2)
                annotation=req("POST",f"/documents/{pdf}/pdf/annotations",{"expected_revision":0,"page":0,"kind":"note","x":0.1,"y":0.2,"w":0.4,"h":0.1,"note":"core note"},201)
                self.assertEqual(c.get(f"/documents/{pdf}/content",headers=h).content,fixture())
                req("PUT",f"/documents/{k}/content",{"expected_revision":0,"text":"园艺花卉"})
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],1)
                self.assertFalse(req("GET",f"/documents/{k}/intelligence")["source_ready"])
            snap=Path(td)/"backup";dest=Path(td)/"restored"
            backup(path,snap);restore(snap,dest);self.assertTrue(inventory(dest)["ok"])
            with TestClient(build(dest)) as c:
                self.assertEqual(c.get("/libraries",headers=h).status_code,401);h=login(c)
                self.assertEqual(req("GET",f"/smart-groups/{g}/results")["total"],2)
                self.assertEqual(req("POST",f"/rules/{rule}/execute",payload)["changed"],2)
                self.assertEqual(req("GET",f"/documents/{pdf}/pdf/annotations")[0]["id"],annotation["id"])
                self.assertEqual(req("POST","/search",{"library_id":lib,"query":"body:数据库索引"})["total"],1)
                self.assertEqual(len(req("GET",f"/documents/{k}/details")["versions"]),2)
