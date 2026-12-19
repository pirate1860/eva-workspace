import unittest,tempfile,uuid,json
from pathlib import Path
from fastapi.testclient import TestClient
from server_system import init,make_app,work_once
from sqlalchemy import select
from jobs.job_queue import jobs
class EventReview(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"system"
        self.u,self.lib,self.a,self.b,self.d=init(self.path,"owner","synthetic-password-123")
        self.app=make_app(self.path,automation=True,start_worker=False)
        self.c=self.enterContext(TestClient(self.app));self.h=self.login(self.c)
        self.definition={"name":"Event","query":"name:note","action":{"kind":"add_tag","value":"reviewed"}}
        self.key=self.req("POST",f"/libraries/{self.lib}/rules",self.definition,201)["id"]
        self.url=f"/system/rules/{self.key}/event-subscriptions"
    def login(self,c,name="owner",password="synthetic-password-123"):
        r=c.post("/auth/login",json={"username":name,"password":password});r.raise_for_status()
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    def req(self,m,url,b=None,code=200,h=None):
        r=self.c.request(m,url,json=b,headers=self.h if h is None else h);self.assertEqual(r.status_code,code,r.text);return r.json()
    def subscribe(self):
        return self.req("POST",self.url,{"request_id":uuid.uuid4().hex,"expected_revision":0,"duration_minutes":60})
    def create(self,name="note.txt",h=None):
        return self.req("POST","/documents",{"library_id":self.lib,"group_id":self.a,"name":name,"text":"event content"},201,h)["id"]
    def drain(self):
        for _ in range(25):
            if work_once(self.app) is None:return
        self.fail("chain did not stop")
    def events(self):
        with self.app.state.db.connect() as c:return list(c.execute(select(jobs).where(jobs.c.kind=="event_review")).mappings())
    def test_create_preview_and_approve(self):
        self.subscribe();k=self.create();self.drain()
        self.assertEqual(len(self.events()),1);j=self.events()[0]
        self.assertEqual(j["state"],"SUCCEEDED")
        self.assertEqual(self.req("GET",f"/documents/{k}/organization")["tags"],[])
        p=self.req("GET",self.url+"/"+j["id"]+"/preview")
        self.req("POST",f"/rules/{self.key}/execute",{x:p[x] for x in ("run_id","preview_digest")})
        self.assertEqual(self.req("GET",f"/documents/{k}/organization")["tags"],["reviewed"])
        self.drain();self.assertEqual(len(self.events()),1)
    def test_edit_and_single_use(self):
        k=self.create();self.drain();self.subscribe()
        self.req("PUT",f"/documents/{k}/content",{"text":"changed","expected_revision":0});self.drain()
        self.create();self.drain()
        self.assertEqual(len(self.events()),1);self.assertEqual(json.loads(self.events()[0]["payload"])["revision"],1)
    def test_no_match(self):
        self.subscribe();self.create("other.txt");self.drain()
        j=self.events()[0];self.assertEqual(json.loads(j["result"]),{"outcome":"NO_MATCH"})
        self.req("GET",self.url+"/"+j["id"]+"/preview",code=409)
    def test_stale_rule(self):
        self.subscribe();self.create()
        self.req("PUT",f"/rules/{self.key}",{**self.definition,"expected_revision":0});self.drain()
        self.assertEqual(self.events()[0]["state"],"FAILED")
    def test_other_actor(self):
        self.subscribe();u=self.app.state.sec.add_user("editor","synthetic-editor-123");self.app.state.sec.grant(u,self.lib,"editor")
        self.create(h=self.login(self.c,"editor","synthetic-editor-123"));self.drain()
        self.assertEqual(self.events(),[])
    def test_dedup(self):
        p={"request_id":"a"*32,"expected_revision":0,"duration_minutes":60}
        self.assertEqual(self.req("POST",self.url,p),self.req("POST",self.url,p))
        self.req("POST",self.url,{**p,"duration_minutes":61},409)
    def test_restore_waiting_subscription(self):
        from system_backup import save,recover
        self.subscribe();snap=self.path.parent/"snap";dest=self.path.parent/"restored"
        save(self.path,snap);recover(snap,dest)
        a=make_app(dest,automation=True,start_worker=False)
        with TestClient(a) as c:
            h=self.login(c);self.assertEqual(c.get(self.url,headers=h).json()["results"][0]["state"],"CANCELLED")
            r=c.post("/documents",headers=h,json={"library_id":self.lib,"group_id":self.a,"name":"note.txt","text":"restored"});self.assertEqual(r.status_code,201)
            with a.state.db.connect() as db:self.assertEqual(list(db.execute(select(jobs).where(jobs.c.kind=="event_review"))),[])

    def test_cancel_waiting(self):
        sid=self.subscribe()["id"]
        for _ in range(2):self.assertEqual(self.req("POST",self.url+"/"+sid+"/cancel")["state"],"CANCELLED")
        self.create();self.drain();self.assertEqual(self.events(),[])
    def test_cancel_consumed(self):
        sid=self.subscribe()["id"];self.create()
        self.req("POST",self.url+"/"+sid+"/cancel",code=409)
        self.drain()
    def test_cancel_other_actor(self):
        sid=self.subscribe()["id"];u=self.app.state.sec.add_user("editor","synthetic-editor-123");self.app.state.sec.grant(u,self.lib,"editor")
        self.req("POST",self.url+"/"+sid+"/cancel",code=404,h=self.login(self.c,"editor","synthetic-editor-123"))
    def test_integrity_event_receipt(self):
        from system_integrity import check
        from sqlalchemy import update
        self.subscribe();self.create();self.drain()
        self.assertTrue(check(self.path)["ok"])
        j=self.events()[0];v=json.loads(j["result"]);v["run_id"]="0"*32
        with self.app.state.db.begin() as c:c.execute(update(jobs).where(jobs.c.id==j["id"]).values(result=json.dumps(v)))
        self.assertFalse(check(self.path)["ok"])

    def scoped_preview(self):
        self.subscribe();key=self.create();self.drain()
        j=self.events()[0]
        p=self.req("GET",self.url+"/"+j["id"]+"/preview")
        return key,p
    def test_only_trigger_document(self):
        other=self.create("note-other.txt");self.drain()
        key,p=self.scoped_preview()
        self.assertEqual(p["matched"],1)
        self.assertEqual(p["scope"]["document_id"],key)
        self.assertEqual([x["id"] for x in p["changes"]],[key])
        self.req("PUT",f"/documents/{other}/tags",{"tags":["unrelated"]})
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")})
        self.assertEqual(self.req("GET",f"/documents/{other}/organization")["tags"],["unrelated"])
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],["reviewed"])
    def test_scope_tamper(self):
        from sqlalchemy import update
        from smart_rules import runs
        other=self.create("note-other.txt");self.drain()
        key,p=self.scoped_preview()
        with self.app.state.db.begin() as c:
            value=json.loads(c.execute(select(runs.c.result).where(runs.c.id==p["run_id"])).scalar_one())
            value["scope"]["document_id"]=other
            c.execute(update(runs).where(runs.c.id==p["run_id"]).values(result=json.dumps(value)))
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")},409)
    def test_scope_stale_revision(self):
        key,p=self.scoped_preview()
        self.req("PUT",f"/documents/{key}/content",{"text":"changed","expected_revision":0})
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")},409)
    def test_scope_scheduled(self):
        other=self.create("note-other.txt");self.drain()
        key,p=self.scoped_preview()
        self.req("POST",f"/system/rules/{self.key}/schedule",{**{k:p[k] for k in ("run_id","preview_digest")},"delay_ms":0})
        self.drain()
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],["reviewed"])
        self.assertEqual(self.req("GET",f"/documents/{other}/organization")["tags"],[])
    def test_legacy_event_approval_blocked(self):
        from sqlalchemy import update
        from smart_rules import runs
        key,p=self.scoped_preview()
        with self.app.state.db.begin() as c:
            value=json.loads(c.execute(select(runs.c.result).where(runs.c.id==p["run_id"])).scalar_one())
            del value["scope"]
            c.execute(update(runs).where(runs.c.id==p["run_id"]).values(result=json.dumps(value)))
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")},409)

    def test_body_dependency_success(self):
        self.req("PUT",f"/rules/{self.key}",{**self.definition,"query":"body:event","expected_revision":0})
        self.req("POST",self.url,{"request_id":uuid.uuid4().hex,"expected_revision":1,"duration_minutes":60})
        key=self.create();self.drain()
        j=self.events()[0];self.assertEqual(j["state"],"SUCCEEDED")
        p=self.req("GET",self.url+"/"+j["id"]+"/preview")
        self.assertEqual(p["matched"],1);self.assertEqual(p["body_unavailable"],0)
    def test_body_dependency_unavailable(self):
        self.subscribe()
        key=self.create("note.bin")
        self.drain()
        j=self.events()[0];self.assertEqual(json.loads(j["result"]),{"outcome":"BODY_UNAVAILABLE"})
        self.assertEqual(self.req("GET",self.url)["results"][0]["outcome"],"BODY_UNAVAILABLE")
        self.req("GET",self.url+"/"+j["id"]+"/preview",code=409)
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],[])
        from system_integrity import check
        self.assertTrue(check(self.path)["ok"])
    def test_body_dependency_revalidation(self):
        key,p=self.scoped_preview()
        from processing import cache
        from sqlalchemy import delete
        with self.app.state.db.begin() as c:c.execute(delete(cache).where(cache.c.document_id==key))
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")},409)
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],[])

    def test_wait_for_extraction_retry(self):
        from sqlalchemy import update
        from processing import cache
        self.subscribe();key=self.create()
        j=self.events()[0];up=json.loads(j["payload"])["extraction_job_id"]
        q=self.app.state.queue
        with q.tx() as c:
            now=q.now(c)
            c.execute(update(jobs).where(jobs.c.id==up).values(state="RETRY_WAIT",attempt=1,available_at=now+60000))
        self.assertIsNone(work_once(self.app))
        self.assertEqual(q.status(j["id"])["attempt"],0)
        q.clock=lambda:now+61000
        self.drain()
        self.assertEqual(q.status(j["id"])["state"],"SUCCEEDED")
        self.assertEqual(json.loads(q.status(j["id"])["result"])["approval_required"],True)
    def test_terminal_extraction_failure(self):
        from sqlalchemy import update
        self.subscribe();self.create()
        j=self.events()[0];up=json.loads(j["payload"])["extraction_job_id"]
        q=self.app.state.queue
        with q.tx() as c:
            c.execute(update(jobs).where(jobs.c.id==up).values(state="FAILED",attempt=3,error_code="handler_error"))
        self.drain()
        self.assertEqual(json.loads(q.status(j["id"])["result"]),{"outcome":"BODY_UNAVAILABLE"})
    def test_wait_for_ocr_retry(self):
        from sqlalchemy import update
        from jobs.job_queue import uid
        from ocr.ocr_engine import identity
        self.subscribe();key=self.create()
        j=self.events()[0];up=json.loads(j["payload"])["extraction_job_id"]
        q=self.app.state.queue
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        with q.tx() as c:
            now=q.now(c);source=identity(c,key)
            c.execute(jobs.insert().values(id=uid(),dedup_key="chain:"+up+":auto_ocr",kind="auto_ocr",payload=json.dumps({"source":source,"actor":self.u,"language":"eng"}),state="RETRY_WAIT",priority=0,initial_delay=0,available_at=now+60000,attempt=1,max_attempts=3))
        # Drain the already ready index task, then verify neither OCR nor event is claimed.
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.assertIsNone(work_once(self.app))
        self.assertEqual(q.status(j["id"])["attempt"],0)
        with q.tx() as c:
            c.execute(update(jobs).where(jobs.c.dedup_key=="chain:"+up+":auto_ocr").values(state="FAILED",attempt=3,error_code="handler_error"))
        self.drain()
        self.assertEqual(json.loads(q.status(j["id"])["result"]),{"outcome":"BODY_UNAVAILABLE"})

    def test_actual_ocr_event_preview(self):
        import shutil,sys
        from automation import actor_scope
        from ocr.ocr_engine import source
        from system_integrity import check
        self.assertIsNotNone(shutil.which("tesseract"),"real OCR required")
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ocr"))
        from test_ocr import raster
        self.req("PUT",f"/rules/{self.key}",{**self.definition,"query":"body:ARCHIVE","expected_revision":0})
        self.req("POST",self.url,{"request_id":uuid.uuid4().hex,"expected_revision":1,"duration_minutes":60})
        with actor_scope(self.u):key=self.app.state.repo.create(self.lib,self.a,"scan.pdf",raster())
        q=self.app.state.queue;j=self.events()[0]
        self.assertEqual(work_once(self.app),"SUCCEEDED")
        self.assertEqual(q.status(j["id"])["attempt"],0)
        with self.app.state.db.connect() as c:self.assertEqual(source(c,key)["state"],"EMPTY")
        self.drain()
        with self.app.state.db.connect() as c:self.assertIn("EVA ARCHIVE",source(c,key)["text"])
        self.assertEqual(q.status(j["id"])["state"],"SUCCEEDED")
        p=self.req("GET",self.url+"/"+j["id"]+"/preview")
        self.assertEqual(p["scope"]["document_id"],key)
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")})
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],["reviewed"])
        self.assertTrue(check(self.path)["ok"])
    def test_integrity_wrong_extraction_source(self):
        from system_integrity import check
        from sqlalchemy import update
        self.create("note-other.txt");self.drain()
        self.subscribe();self.create();self.drain()
        self.assertTrue(check(self.path)["ok"])
        j=self.events()[0];payload=json.loads(j["payload"])
        with self.app.state.db.begin() as c:
            other=c.execute(select(jobs.c.id).where(jobs.c.kind=="extract_body",jobs.c.id!=payload["extraction_job_id"])).scalar_one()
            payload["extraction_job_id"]=other
            c.execute(update(jobs).where(jobs.c.id==j["id"]).values(payload=json.dumps(payload)))
        self.assertFalse(check(self.path)["ok"])
    def test_integrity_scope_mismatch(self):
        from system_integrity import check
        from sqlalchemy import update
        from smart_rules import runs
        key,p=self.scoped_preview()
        self.assertTrue(check(self.path)["ok"])
        with self.app.state.db.begin() as c:
            value=json.loads(c.execute(select(runs.c.result).where(runs.c.id==p["run_id"])).scalar_one())
            value["scope"]["revision"]+=1
            c.execute(update(runs).where(runs.c.id==p["run_id"]).values(result=json.dumps(value)))
        self.assertFalse(check(self.path)["ok"])

    def test_actual_chinese_ocr_event(self):
        from PIL import Image,ImageDraw,ImageFont
        from io import BytesIO
        from automation import actor_scope
        from ocr.ocr_engine import source
        from system_integrity import check
        self.app.state.auto_ocr_language="chi_sim"
        self.req("PUT",f"/rules/{self.key}",{**self.definition,"query":"body:知识管理","expected_revision":0})
        self.req("POST",self.url,{"request_id":uuid.uuid4().hex,"expected_revision":1,"duration_minutes":60})
        im=Image.new("RGB",(1200,320),"white")
        font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",100,index=2)
        ImageDraw.Draw(im).text((60,70),"知识管理 文档归档",font=font,fill="black")
        b=BytesIO();im.save(b,format="PDF",resolution=150)
        with actor_scope(self.u):key=self.app.state.repo.create(self.lib,self.a,"chinese.pdf",b.getvalue())
        self.drain()
        with self.app.state.db.connect() as c:
            text=source(c,key)["text"]
        self.assertIn("知识管理",text)
        j=self.events()[0];p=self.req("GET",self.url+"/"+j["id"]+"/preview")
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")})
        self.assertEqual(self.req("GET",f"/documents/{key}/organization")["tags"],["reviewed"])
        self.assertTrue(check(self.path)["ok"])
    def test_duplicate_provenance_rejected(self):
        from jobs.job_queue import uid
        key,p=self.scoped_preview()
        j=dict(self.events()[0]);j["id"]=uid();j["dedup_key"]="synthetic-corrupt-duplicate"
        with self.app.state.db.begin() as c:c.execute(jobs.insert().values(**j))
        self.req("POST",f"/rules/{self.key}/execute",{k:p[k] for k in ("run_id","preview_digest")},409)
    def test_invalid_auto_ocr_language(self):
        with self.assertRaises(ValueError):make_app(self.path,auto_ocr_language="invalid")
