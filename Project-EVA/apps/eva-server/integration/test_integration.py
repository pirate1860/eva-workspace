import unittest,tempfile
from pathlib import Path
from hashlib import sha256
from fastapi.testclient import TestClient
from server import initialize,build
class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)
        self.user,self.lib,self.a,self.b,self.doc=initialize(self.path,"owner","synthetic-password-123")
        self.app=build(self.path); self.client=TestClient(self.app); self.client.__enter__()
        self.login()
    def login(self):
        r=self.client.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"})
        self.assertEqual(r.status_code,200,r.text)
        self.h={"Authorization":"Bearer "+r.json()["access_token"]}
    def tearDown(self):
        self.client.__exit__(None,None,None);self.tmp.cleanup()
    def req(self,m,path,**kw): return self.client.request(m,path,headers=self.h,**kw)
    def test_home_and_health(self):
        r=self.client.get("/"); self.assertEqual(r.status_code,200);self.assertIn("EVA Workspace 0.2.0",r.text)
        self.assertEqual(self.client.get("/health").json()["mode"],"local-experiment")
        self.assertIn("frame-ancestors",r.headers["content-security-policy"])
    def test_login_required(self):
        for url in ["/libraries",f"/libraries/{self.lib}/trash",f"/documents/{self.doc}/details"]:
            self.assertEqual(self.client.get(url).status_code,401)
    def test_host_and_origin(self):
        self.assertEqual(self.client.get("/",headers={"Host":"evil.example"}).status_code,400)
        self.assertEqual(self.client.post("/auth/login",headers={"Origin":"https://evil.example"},json={}).status_code,403)
    def test_list(self):
        self.assertEqual(self.req("GET","/libraries").json()[0]["id"],self.lib)
        self.assertEqual(len(self.req("GET",f"/libraries/{self.lib}/groups").json()),3)
        self.assertEqual(self.req("GET",f"/groups/{self.b}/documents").json()[0]["id"],self.doc)
    def test_edit_details(self):
        r=self.req("PUT",f"/documents/{self.doc}/content",json={"text":"changed","expected_revision":0})
        self.assertEqual(r.status_code,200,r.text)
        d=self.req("GET",f"/documents/{self.doc}/details").json()
        self.assertEqual(len(d["versions"]),2)
        self.assertEqual(self.req("GET",f"/documents/{self.doc}").json()["text"],"changed")
    def test_replicate_trash_restore(self):
        d=self.doc
        self.assertEqual(self.req("POST",f"/documents/{d}/replicate",json={"group_id":self.a}).status_code,200)
        self.assertEqual(len(self.req("GET",f"/documents/{d}/details").json()["placements"]),2)
        for g in [self.a,self.b]: self.assertEqual(self.req("DELETE",f"/documents/{d}/placements/{g}").status_code,200)
        self.assertEqual(self.req("GET",f"/libraries/{self.lib}/trash").json()[0]["id"],d)
        self.assertEqual(self.req("POST",f"/documents/{d}/restore",json={"group_id":self.a}).status_code,200)
        self.assertEqual(self.req("GET",f"/libraries/{self.lib}/trash").json(),[])
    def test_create_copy(self):
        r=self.req("POST","/documents",json={"library_id":self.lib,"group_id":self.a,"name":"x.md","text":"alpha"})
        self.assertEqual(r.status_code,201,r.text); k=r.json()["id"]
        r=self.req("POST",f"/documents/{k}/duplicate",json={"group_id":self.b})
        self.assertEqual(r.status_code,201,r.text);self.assertNotEqual(k,r.json()["id"])
    def test_upload_download(self):
        data=b"\x00\x01\xffabcdef"
        r=self.req("POST","/uploads",json={"library_id":self.lib,"group_id":self.a,"name":"binary.dat","size":len(data),"sha256":sha256(data).hexdigest(),"part_size":3})
        self.assertEqual(r.status_code,201,r.text); sid=r.json()["id"]
        for n,start in enumerate(range(0,len(data),3)):
            chunk=data[start:start+3]
            r=self.client.put(f"/uploads/{sid}/parts/{n}",headers={**self.h,"X-Content-SHA256":sha256(chunk).hexdigest()},content=chunk)
            self.assertEqual(r.status_code,200,r.text)
        r=self.req("POST",f"/uploads/{sid}/complete");self.assertEqual(r.status_code,200,r.text)
        k=r.json()["document_id"]
        self.assertEqual(self.req("GET",f"/documents/{k}/content").content,data)
        r=self.client.get(f"/documents/{k}/content",headers={**self.h,"Range":"bytes=1-3"})
        self.assertEqual((r.status_code,r.content),(206,data[1:4]))
    def test_restart(self):
        self.req("PUT",f"/documents/{self.doc}/content",json={"text":"restart proof","expected_revision":0})
        self.client.__exit__(None,None,None)
        self.app=build(self.path); self.client=TestClient(self.app);self.client.__enter__()
        self.login()
        self.assertEqual(self.req("GET",f"/documents/{self.doc}").json()["text"],"restart proof")
    def test_duplicate_initialization(self):
        with self.assertRaises(ValueError):initialize(self.path,"other","another-password-123")
    def test_logout(self):
        self.assertEqual(self.req("POST","/auth/logout").status_code,200)
        self.assertEqual(self.req("GET","/libraries").status_code,401)
    def test_request_size(self):
        r=self.client.post("/documents",headers={**self.h,"Content-Length":str(6*1024*1024)},content=b"{}")
        self.assertEqual(r.status_code,413)
    def test_throttle(self):
        # Count includes setup login. Invalid payloads still count at boundary.
        for _ in range(9): self.assertEqual(self.client.post("/auth/login",json={}).status_code,422)
        self.assertEqual(self.client.post("/auth/login",json={}).status_code,429)
if __name__=="__main__":unittest.main()
