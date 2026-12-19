import unittest,tempfile,json
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
from intelligence_eval.ranking import rank
class Candidate(unittest.TestCase):
    def test_noise(self):
        r={"a":{"body":"reference notes","title":"test","tags":[]},"b":{"body":"reference notes database index","title":"test","tags":[]}}
        self.assertEqual(rank(r,"a",{"g":{"b"}})["related"],[])
    def test_exclusion_and_explanation(self):
        r={k:{"body":"database index transaction query storage optimization","title":"database","tags":["index"]} for k in ("a","b")}
        x=rank(r,"a",{"current":{"a","b"},"other":{"b"}},excluded=["current"])
        self.assertEqual(x["related"][0]["id"],"b")
        self.assertEqual(x["related"][0]["components"]["body"],1)
        self.assertEqual([g["id"] for g in x["classifications"]],["other"])
    def test_api(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"system";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
            app=make_app(path)
            with TestClient(app) as c:
                h={"Authorization":"Bearer "+c.post("/auth/login",json={"username":"owner","password":"synthetic-password-123"}).json()["access_token"]}
                def create(name):
                    r=c.post("/documents",headers=h,json={"library_id":lib,"group_id":a,"name":name,"text":"数据库索引事务查询优化存储策略"})
                    self.assertEqual(r.status_code,201,r.text);k=r.json()["id"]
                    self.assertEqual(c.post(f"/documents/{k}/extraction",headers=h).status_code,200);return k
                k=create("数据库索引.md");other=create("数据库索引策略.md")
                url=f"/system/documents/{k}/intelligence"
                self.assertEqual(c.get(url).status_code,401)
                r=c.get(url,headers=h);self.assertEqual(r.status_code,200,r.text)
                self.assertEqual(r.json()["related"][0]["id"],other);self.assertTrue(r.json()["experimental"])
                self.assertEqual(c.get(f"/documents/{k}/intelligence",headers=h).json()["algorithm"],"tfidf-char-bigram-v1")
                c.put(f"/documents/{other}/content",headers=h,json={"text":"changed","expected_revision":0})
                self.assertEqual(c.get(url,headers=h).json()["related"],[])
