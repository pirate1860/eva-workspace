import test from "node:test";
import assert from "node:assert/strict";
import {Store} from "../state-build/store.js";
import {Api} from "../state-build/api.js";
const lib={id:"l",name:"Research",role:"owner"},a={id:"a",name:"A",parent_id:null},b={id:"b",name:"B",parent_id:null},doc={id:"d",name:"notes.md",revision:0};
const response=(x,status=200)=>new Response(JSON.stringify(x),{status,headers:{"Content-Type":"application/json"}});
function fixture(overrides={}){
 const calls=[];let rev=0;
 const fetcher=async(path,opts)=>{calls.push({path,opts});if(overrides[path])return overrides[path](opts);
 if(path==="/auth/login")return response({access_token:"synthetic"});
 if(path==="/auth/logout")return response({ok:true});
 if(path==="/libraries")return response([lib]);
 if(path==="/libraries/l/tree")return response([a,b]);
 if(path==="/libraries/l/smart-groups")return response([{id:"s",name:"Dynamic",query:"body:test",revision:0}]);
 if(path==="/groups/a/documents"||path==="/groups/b/documents")return response([{...doc,revision:rev}]);
 if(path==="/documents/d/details")return response({document:{...doc,revision:rev},placements:[a],versions:[{number:rev,sha256:"a".repeat(64)}]});
 if(path==="/documents/d/organization")return response({tags:["test"],favorite:false,comment:"",rating:0});
 if(path==="/documents/d")return response({text:"test"});
 if(path==="/documents/d/content"){rev++;return response({revision:rev})}
 if(path==="/search"||path==="/smart-groups/s/results?limit=100")return response({results:[doc],total:120,body_unavailable:0});
 if(path==="/libraries/l/trash"||path==="/libraries/l/favorites")return response([]);
 throw Error(path)};
 return {store:new Store(new Api(fetcher)),calls};
}
test("login and authenticated navigation",async()=>{const {store,calls}=fixture();await store.login("owner","password");assert.equal(store.snapshot().text,"test");assert.equal(store.snapshot().org.tags[0],"test");assert.equal(calls[1].opts.headers.Authorization,"Bearer synthetic");assert.equal(calls[0].opts.headers.Authorization,undefined)});
test("search count and smart group",async()=>{const {store}=fixture();await store.login("owner","password");await store.chooseView({kind:"search",query:"body:test"});assert.equal(store.snapshot().total,120);await store.chooseView({kind:"smart",id:"s"});assert.equal(store.snapshot().rows.length,1)});
test("refresh retains selection",async()=>{const {store}=fixture();await store.login("owner","password");await store.refresh();assert.equal(store.snapshot().selected,"d")});
test("empty view clears private content",async()=>{const {store}=fixture();await store.login("owner","password");await store.chooseView({kind:"trash"});assert.equal(store.snapshot().detail,null);assert.equal(store.snapshot().text,null)});
test("save binds revision",async()=>{const {store,calls}=fixture();await store.login("owner","password");await store.save("new",0,"d");assert.equal(store.snapshot().detail.document.revision,1);assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/content")).opts.body),{text:"new",expected_revision:0})});
test("stale draft not submitted",async()=>{const {store,calls}=fixture();await store.login("owner","password");await store.save("new",9,"d");assert.equal(calls.some(c=>c.path.endsWith("/content")),false)});
test("late view response ignored",async()=>{let release;const {store}=fixture({"/groups/b/documents":()=>new Promise(r=>{release=r})});await store.login("owner","password");const old=store.chooseView({kind:"group",id:"b"});await store.chooseView({kind:"favorites"});release(response([doc]));await old;assert.equal(store.snapshot().view.kind,"favorites");assert.equal(store.snapshot().rows.length,0)});
test("logout discards late private response",async()=>{let release;const {store}=fixture({"/groups/b/documents":()=>new Promise(r=>{release=r})});await store.login("owner","password");const old=store.chooseView({kind:"group",id:"b"});await store.logout();release(response([doc]));await old;assert.equal(store.snapshot().username,"");assert.equal(store.snapshot().rows.length,0)});
test("401 clears session",async()=>{const {store}=fixture({"/groups/b/documents":()=>response({detail:"expired"},401)});await store.login("owner","password");await store.chooseView({kind:"group",id:"b"});assert.equal(store.snapshot().username,"");assert.match(store.snapshot().error,/会话/)});
test("403/404 error does not retain prior document",async()=>{const {store}=fixture({"/groups/b/documents":()=>response({detail:"resource not found"},404)});await store.login("owner","password");await store.chooseView({kind:"group",id:"b"});assert.equal(store.snapshot().detail,null);assert.equal(store.snapshot().error,"resource not found")});
test("API rejects external URL and redirects",async()=>{const {store,calls}=fixture();await store.login("owner","password");assert.equal(calls[0].opts.redirect,"error");await assert.rejects(new Api().request("//example.com","secret"))});

test("navigation cannot replace in-flight save",async()=>{let release;const {store}=fixture({"/documents/d/content":()=>new Promise(r=>{release=r})});await store.login("owner","password");const pending=store.save("new",0,"d");await store.chooseView({kind:"favorites"});assert.equal(store.snapshot().view.kind,"group");release(response({revision:1}));await pending;assert.equal(store.snapshot().view.kind,"group")});
test("server revision conflict is surfaced",async()=>{const {store}=fixture({"/documents/d/content":()=>response({detail:"stale revision"},409)});await store.login("owner","password");await store.save("new",0,"d");assert.equal(store.snapshot().error,"stale revision");assert.equal(store.snapshot().detail.document.revision,0)});

test("create group refreshes tree and navigates",async()=>{
 const {store,calls}=fixture({"/libraries/l/groups":()=>response({id:"b"},201)});
 await store.login("owner","password");await store.createGroup(" New group ","a");
 const req=calls.find(c=>c.path==="/libraries/l/groups");
 assert.deepEqual(JSON.parse(req.opts.body),{name:"New group",parent_id:"a"});
 assert.deepEqual(store.snapshot().view,{kind:"group",id:"b"});
});
test("tags write binds selected document and reloads view",async()=>{
 const {store,calls}=fixture({"/documents/d/tags":()=>response({tags:["new"]})});
 await store.login("owner","password");await store.setTags([" new ","new",""],"d",0);
 const req=calls.find(c=>c.path==="/documents/d/tags");
 assert.deepEqual(JSON.parse(req.opts.body),{tags:["new"]});
 assert.equal(req.opts.method,"PUT");assert.equal(store.snapshot().selected,"d");
});
test("stale tags and unknown group parent do not write",async()=>{
 const {store,calls}=fixture();await store.login("owner","password");
 await store.setTags(["new"],"d",99);await store.createGroup("New","unknown");
 assert.equal(calls.some(c=>c.path.endsWith("/tags")||c.path==="/libraries/l/groups"),false);
});
test("reader cannot create groups or edit tags",async()=>{
 const {store,calls}=fixture({"/libraries":()=>response([{...lib,role:"reader"}])});
 await store.login("reader","password");await store.createGroup("New",null);await store.setTags(["x"],"d",0);
 assert.equal(calls.some(c=>c.path.endsWith("/tags")||c.path==="/libraries/l/groups"),false);
});

test("single file import verifies hashes and refreshes selected group",async()=>{
 const {store,calls}=fixture({"/uploads":()=>response({id:"up"},201),"/uploads/up/parts/0":()=>response({ok:true}),"/uploads/up/complete":()=>response({document_id:"d"})});
 await store.login("owner","password");
 const bytes=new TextEncoder().encode("abc");
 await store.importFile({name:"new.txt",size:3,arrayBuffer:async()=>bytes.buffer});
 const init=JSON.parse(calls.find(c=>c.path==="/uploads").opts.body);
 assert.equal(init.sha256,"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
 assert.equal(init.group_id,"a");
 const part=calls.find(c=>c.path==="/uploads/up/parts/0").opts;
 assert.equal(part.headers["X-Content-SHA256"],init.sha256);
 assert.equal(part.headers["Content-Type"],"application/octet-stream");
 assert.deepEqual(new Uint8Array(part.body),bytes);
 assert.equal(store.snapshot().selected,"d");assert.equal(store.snapshot().error,"");
});
test("oversize import and non-group import rejected",async()=>{
 const {store,calls}=fixture();await store.login("owner","password");
 await store.importFile({name:"large",size:32*1024*1024+1,arrayBuffer:async()=>{throw Error("must not read")}});
 await store.chooseView({kind:"favorites"});
 await store.importFile({name:"small",size:1,arrayBuffer:async()=>{throw Error("must not read")}});
 assert.equal(calls.some(c=>c.path==="/uploads"),false);
});
test("favorite and properties use selected document",async()=>{
 const {store,calls}=fixture({"/documents/d/favorite":()=>response({favorite:true}),"/documents/d/properties":()=>response({ok:true})});
 await store.login("owner","password");await store.setFavorite(true,"d");await store.setProperties("备注",4,"d",0);
 assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/favorite")).opts.body),{favorite:true});
 assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/properties")).opts.body),{comment:"备注",rating:4});
});
test("reader can favorite but cannot import or edit properties",async()=>{
 const {store,calls}=fixture({"/libraries":()=>response([{...lib,role:"reader"}]),"/documents/d/favorite":()=>response({favorite:true})});
 await store.login("reader","password");await store.setFavorite(true,"d");await store.setProperties("x",3,"d",0);
 await store.importFile({name:"x",size:1,arrayBuffer:async()=>{throw Error("must not read")}});
 assert.equal(calls.filter(c=>c.path.endsWith("/favorite")).length,1);
 assert.equal(calls.some(c=>c.path==="/uploads"||c.path.endsWith("/properties")),false);
});
test("invalid rating and stale metadata selection rejected",async()=>{
 const {store,calls}=fixture();await store.login("owner","password");
 await store.setProperties("x",6,"d",0);await store.setProperties("x",3,"d",99);await store.setFavorite(true,"other");
 assert.equal(calls.some(c=>c.path.endsWith("/properties")||c.path.endsWith("/favorite")),false);
});

const pdfDoc={...doc,name:"sample.pdf"};
const png=()=>new Response(new Uint8Array([137,80,78,71,13,10,26,10]),{headers:{"Content-Type":"image/png"}});
function pdfFixture(extra={}){return fixture({"/groups/a/documents":()=>response([pdfDoc]),"/documents/d/details":()=>response({document:pdfDoc,placements:[a],versions:[]}),"/documents/d/pdf":()=>response({revision:0,pages:2}),"/documents/d/pdf/pages/0?revision=0":png,"/documents/d/pdf/pages/1?revision=0":png,"/documents/d/pdf/annotations?revision=0":()=>response([]),...extra})}
test("PDF page requests are authenticated and revision bound",async()=>{
 const {store,calls}=pdfFixture();await store.login("owner","password");await store.openPdf();assert.equal(store.snapshot().pdf.pages,2);
 await store.openPdf(1);assert.equal(store.snapshot().pdf.page,1);assert.equal(calls.find(c=>c.path.includes("/pages/1")).opts.headers.Authorization,"Bearer synthetic");
});
test("stale PDF revision and invalid PNG are rejected",async()=>{
 const a=pdfFixture({"/documents/d/pdf":()=>response({revision:1,pages:2})});await a.store.login("owner","password");await a.store.openPdf();assert.equal(a.store.snapshot().pdf,null);assert.match(a.store.snapshot().error,/版本/);
 const b=pdfFixture({"/documents/d/pdf/pages/0?revision=0":()=>new Response("bad",{headers:{"Content-Type":"image/png"}})});await b.store.login("owner","password");await b.store.openPdf();assert.equal(b.store.snapshot().pdf,null);assert.match(b.store.snapshot().error,/image/);
});
test("late PDF response cannot repopulate cleared view",async()=>{
 let release;const {store}=pdfFixture({"/documents/d/pdf/pages/0?revision=0":()=>new Promise(r=>{release=r})});
 await store.login("owner","password");const pending=store.openPdf();while(!release)await new Promise(r=>setTimeout(r,0));await store.chooseView({kind:"trash"});release(png());await pending;assert.equal(store.snapshot().pdf,null);
});
test("extracted text preview is revision-bound and cleared on navigation",async()=>{
 const {store}=fixture({"/documents/d/extraction":()=>response({revision:0,state:"READY",mime:"text/plain",text:"知识管理"})});await store.login("owner","password");await store.previewExtraction();assert.equal(store.snapshot().extraction.text,"知识管理");await store.chooseView({kind:"trash"});assert.equal(store.snapshot().extraction,null);
});

const suggestions={algorithm:"tfidf-char-bigram-v1",source_ready:true,eligible:2,body_unavailable:0,related:[{id:"other",name:"Other",score:.8,shared_terms:["test"]}],classifications:[{id:"b",name:"B",score:.7,examples:[]}]};
test("intelligence loads and classification binds selected revision",async()=>{
 const {store,calls}=fixture({"/documents/d/intelligence":()=>response(suggestions),"/system/documents/d/classify":()=>response({created:true})});
 await store.login("owner","password");await store.loadIntelligence();assert.equal(store.snapshot().intelligence.related[0].id,"other");
 await store.classify("b","d",0);const req=calls.find(c=>c.path.endsWith("/classify"));
 assert.deepEqual(JSON.parse(req.opts.body),{group_id:"b",expected_revision:0});
 assert.equal(store.snapshot().selected,"d");assert.equal(store.snapshot().intelligence,null);
});
test("classification requires current recommendation and writer permission",async()=>{
 const {store,calls}=fixture({"/libraries":()=>response([{...lib,role:"reader"}]),"/documents/d/intelligence":()=>response(suggestions)});
 await store.login("reader","password");await store.loadIntelligence();await store.classify("b","d",0);
 assert.equal(calls.some(c=>c.path.endsWith("/classify")),false);
 const owner=fixture({"/documents/d/intelligence":()=>response(suggestions)});
 await owner.store.login("owner","password");await owner.store.classify("b","d",0);await owner.store.loadIntelligence();await owner.store.classify("a","d",0);await owner.store.classify("b","d",1);
 assert.equal(owner.calls.some(c=>c.path.endsWith("/classify")),false);
});
test("late intelligence response cannot repopulate another view",async()=>{
 let release;const {store}=fixture({"/documents/d/intelligence":()=>new Promise(r=>{release=r})});
 await store.login("owner","password");const pending=store.loadIntelligence();while(!release)await new Promise(r=>setTimeout(r,0));await store.chooseView({kind:"trash"});release(response(suggestions));await pending;
 assert.equal(store.snapshot().intelligence,null);
});

test("placement operations distinguish move reference duplicate and removal",async()=>{
 const {store,calls}=fixture({"/documents/d/move":()=>response({ok:true}),"/documents/d/replicate":()=>response({ok:true}),"/documents/d/duplicate":()=>response({id:"copy"},201),"/documents/d/placements/a":()=>response({ok:true})});
 await store.login("owner","password");
 await store.changePlacement("move","d",0,"a","b");
 await store.changePlacement("replicate","d",0,null,"b");
 await store.changePlacement("duplicate","d",0,null,"b");
 await store.changePlacement("remove","d",0,"a",null);
 assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/move")).opts.body),{source_group_id:"a",target_group_id:"b"});
 assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/replicate")).opts.body),{group_id:"b"});
 assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/duplicate")).opts.body),{group_id:"b"});
 assert.equal(calls.find(c=>c.path.endsWith("/placements/a")).opts.method,"DELETE");
});
test("placement guards reject invalid sources targets and revisions",async()=>{
 const {store,calls}=fixture();await store.login("owner","password");
 await store.changePlacement("move","d",0,"unknown","b");
 await store.changePlacement("replicate","d",0,null,"a");
 await store.changePlacement("duplicate","d",9,null,"b");
 await store.changePlacement("remove","other",0,"a",null);
 await store.changePlacement("duplicate","d",0,null,"unknown");
 assert.equal(calls.some(c=>["POST","DELETE"].includes(c.opts.method)&&c.path.startsWith("/documents/")),false);
});
test("reader cannot mutate placements in workspace",async()=>{
 const {store,calls}=fixture({"/libraries":()=>response([{...lib,role:"reader"}])});
 await store.login("reader","password");await store.changePlacement("replicate","d",0,null,"b");await store.changePlacement("remove","d",0,"a",null);
 assert.equal(calls.some(c=>["POST","DELETE"].includes(c.opts.method)&&c.path.startsWith("/documents/")),false);
});

const mark={id:"mark",page:0,kind:"highlight",x:.1,y:.1,w:.2,h:.05,note:"重点"};
test("PDF annotations load create and delete with page revision guards",async()=>{
 let marks=[];
 const {store,calls}=pdfFixture({"/documents/d/pdf/annotations?revision=0":()=>response(marks),"/documents/d/pdf/annotations":()=>{marks=[mark];return response(mark,201)},"/documents/d/pdf/annotations/mark?revision=0":()=>{marks=[];return response({ok:true})}});
 await store.login("owner","password");await store.openPdf();
 const {id,page,...input}=mark;
 await store.addAnnotation(input,"d",0,0);
 assert.equal(store.snapshot().pdf.annotations.length,1);
 assert.deepEqual(JSON.parse(calls.find(c=>c.path==="/documents/d/pdf/annotations").opts.body),{...input,page:0,expected_revision:0});
 await store.deleteAnnotation("mark","d",0);assert.equal(store.snapshot().pdf.annotations.length,0);
});
test("annotation writes reject invalid geometry and stale selection",async()=>{
 const {store,calls}=pdfFixture();await store.login("owner","password");await store.openPdf();
 const {id,page,...input}=mark;
 await store.addAnnotation({...input,x:.9,w:.2},"d",0,0);
 await store.addAnnotation(input,"d",1,0);await store.addAnnotation(input,"d",0,1);
 await store.deleteAnnotation("unknown","d",0);
 assert.equal(calls.some(c=>c.path.includes("annotations")&&["POST","DELETE"].includes(c.opts.method)),false);
});
test("OCR enqueue and task refresh are selection bound",async()=>{
 const jobs={results:[{id:"job",kind:"ocr_pdf",state:"QUEUED",attempt:0,max_attempts:3,error_code:null}],truncated:false};
 const {store,calls}=pdfFixture({"/system/documents/d/ocr":()=>response({id:"job"}),"/system/documents/d/jobs":()=>response(jobs)});
 await store.login("owner","password");await store.enqueueOcr("d",1);await store.enqueueOcr("d",0);
 assert.equal(calls.filter(c=>c.path.endsWith("/ocr")).length,1);
 assert.equal(store.snapshot().jobs.results[0].id,"job");
 await store.loadJobs();await store.chooseView({kind:"trash"});assert.equal(store.snapshot().jobs,null);
});
test("reader cannot write annotations OCR or restore",async()=>{
 const {store,calls}=pdfFixture({"/libraries":()=>response([{...lib,role:"reader"}])});
 await store.login("reader","password");await store.openPdf();
 const {id,page,...input}=mark;await store.addAnnotation(input,"d",0,0);await store.enqueueOcr("d",0);await store.restoreDocument("d","b");
 assert.equal(calls.some(c=>c.path.includes("/documents/d/")&&["POST","DELETE"].includes(c.opts.method)),false);
});
test("restore uses trashed document identity and known target",async()=>{
 let trashed=true;
 const {store,calls}=fixture({"/libraries/l/trash":()=>response([{...doc,trashed:true}]),"/documents/d/details":()=>response({document:{...doc,trashed},placements:trashed?[]:[b],versions:[]}),"/documents/d/restore":()=>{trashed=false;return response({ok:true})}});
 await store.login("owner","password");await store.chooseView({kind:"trash"});
 await store.restoreDocument("d","unknown");await store.restoreDocument("d","b");
 assert.equal(calls.filter(c=>c.path.endsWith("/restore")).length,1);
 assert.deepEqual(JSON.parse(calls.find(c=>c.path.endsWith("/restore")).opts.body),{group_id:"b"});
 assert.deepEqual(store.snapshot().view,{kind:"group",id:"b"});assert.equal(store.snapshot().detail.document.trashed,false);
});
