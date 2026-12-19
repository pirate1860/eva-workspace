import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app
from tag_tree import project
class TagTree(unittest.TestCase):
    def test_projection(self):
        r=project([("研究","a"),("研究/数据库","a"),("研究/数据库","b"),("研究/文献","a"),("bad//tag","a")])
        nodes={x["path"]:x for x in r["nodes"]}
        self.assertEqual(nodes["研究"]["direct_count"],1)
        self.assertEqual(nodes["研究"]["subtree_count"],2)
        self.assertEqual(nodes["研究/数据库"]["parent"],"研究")
        self.assertEqual(r["flat_tags"],[{"tag":"bad//tag","count":1}])
    def test_virtual_parent(self):
        r=project([("a/b/c","d")]);self.assertEqual(len(r["nodes"]),3)
        self.assertEqual(r["nodes"][0]["direct_count"],0)
    def test_literal_legacy(self):
        for t in ["/a","a/","a/../b","a/ b","a/b/c/d/e/f/g/h/i"]:
            self.assertEqual(project([(t,"d")])["flat_tags"][0]["tag"],t)
    def test_http_scope_and_trash(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"data";u,lib,a,b,d=init(path,"owner","synthetic-password-123")
            app=make_app(path)
            with TestClient(app) as c:
                def login(n,pw):
                    r=c.post("/auth/login",json={"username":n,"password":pw});r.raise_for_status();return {"Authorization":"Bearer "+r.json()["access_token"]}
                h=login("owner","synthetic-password-123")
                def req(m,url,body=None,headers=h,code=200):
                    r=c.request(m,url,json=body,headers=headers);self.assertEqual(r.status_code,code,r.text);return r.json()
                req("PUT",f"/documents/{d}/tags",{"tags":["研究/数据库","研究/文献"]})
                req("POST",f"/documents/{d}/replicate",{"group_id":b})
                url=f"/system/libraries/{lib}/tag-tree"
                self.assertEqual(req("GET",url)["nodes"][0]["subtree_count"],1)
                reader=app.state.sec.add_user("reader","synthetic-reader-123");rh=login("reader","synthetic-reader-123")
                req("GET",url,headers=rh,code=404)
                app.state.sec.grant(reader,lib,"reader")
                self.assertEqual(req("GET",url,headers=rh)["nodes"][0]["subtree_count"],1)
                for g in req("GET",f"/documents/{d}/details")["placements"]:req("DELETE",f"/documents/{d}/placements/{g['id']}")
                self.assertEqual(req("GET",url)["nodes"],[])
