const assert=require("node:assert/strict");
const {Store}=require("./eva-store.js");
/* 假后端：只实现登录、列分组、列文档、补水和编辑正文这几条路径，用来验证数据层的流程。 */
class FakeApi{
  constructor(opts){this.opts=opts||{};this.token=null;this.puts=[];this.posts=[];this.failNext=null;
    this.docs=[{id:"d1",name:"笔记.md",revision:0,trashed:false,library_id:"L"}];this.tags=["研究"];this.text="旧内容"}
  async login(u,p){if(p!=="ok")throw Object.assign(new Error("用户名或密码错误"),{status:401});this.token="T";return{access_token:"T"}}
  async get(path){
    const r=body=>path.endsWith("/content")?{headers:{get:()=>"bytes 0-0/2048"}}:body;
    if(this.failNext){const f=this.failNext;this.failNext=null;if(f.status===401&&this.opts.onUnauthorized)this.opts.onUnauthorized();throw f}
    if(path==="/libraries")return r([{id:"L",name:"资料库",role:"owner"}]);
    if(path==="/libraries/L/tree")return r([{id:"G",name:"收件箱",parent_id:null}]);
    if(path==="/libraries/L/smart-groups")return r([]);
    if(path==="/libraries/L/trash"||path==="/groups/G/documents")return r(this.docs);
    if(path==="/documents/d1/details")return r({document:this.docs[0],placements:[{id:"G",name:"收件箱"}],versions:[{number:1,sha256:"abc"}]});
    if(path==="/documents/d1/organization")return r({tags:this.tags,favorite:true,comment:"备注",rating:3});
    if(path==="/documents/d1/extraction")return r({state:"READY",text:this.text,mime:"text/markdown"});
    if(path==="/documents/d1/content")return r(null);
    throw Object.assign(new Error("resource not found"),{status:404});
  }
  async post(path,body){this.posts.push([path,body]);
    if(path==="/documents/d1/extraction")return{state:"READY"};
    throw Object.assign(new Error("resource not found"),{status:404});
  }
  async put(path,body){this.puts.push([path,body]);
    if(path==="/documents/d1/tags"){this.tags=body.tags;return{tags:body.tags}}
    if(path==="/documents/d1/content"){if(body.expected_revision!==this.docs[0].revision)throw Object.assign(new Error("内容已被其他操作修改，请刷新后重试"),{status:409});this.text=body.text;this.docs[0].revision++;return{revision:this.docs[0].revision}}
    if(path==="/documents/d1/favorite"){return{favorite:body.favorite}}
    throw Object.assign(new Error("resource not found"),{status:404});
  }
  async del(){throw Object.assign(new Error("resource not found"),{status:404})}
}
(async()=>{
const api=new FakeApi(),store=new Store(function(o){api.opts=o;return api});const S=store.state;let events=[];for(const n of ["change","grid","reader","inspector","sidebar","session","status","page"])store.on(n,()=>events.push(n));
/* 1. 登录后自动打开第一个资料库：树、文档、分组键登记齐全 */
await store.login("owner","ok");assert.equal(S.session,true);assert.equal(S.library.id,"L");
assert.deepEqual(S.docs.map(d=>[d.id,d.name,d.kind,d.date]),[["d1","笔记.md","Markdown","—"]]);
assert.equal(S.index.label["lib:L"],"资料库");assert.equal(S.index.label["grp:G"],"收件箱");assert.equal(S.index.parent["grp:G"],"lib:L");
assert.ok(events.includes("session")&&events.includes("change"));
/* 2. 补水：标签、收藏、所在分组、版本、大小都来自后端 */
await store.hydrateAll();const d=S.docs[0];assert.deepEqual(d.tags,["研究"]);assert.equal(d.favorite,true);assert.equal(d.comment,"备注");assert.equal(d.rating,3);
assert.deepEqual(d.groups,[{id:"G",name:"收件箱"}]);assert.equal(d.versions[0].number,1);assert.equal(d.size,"2.0 KB");assert.equal(d.hydrated,true);
/* 3. 写标签、取消收藏都落到后端 */
await store.setTags(d,[" 研究 ","新标签","研究"]);assert.deepEqual(api.puts.at(-1)[1],{tags:["研究","新标签"]});assert.deepEqual(d.tags,["研究","新标签"]);
await store.toggleFavorite(d);assert.deepEqual(api.puts.at(-1),["/documents/d1/favorite",{favorite:false}]);assert.equal(d.favorite,false);
/* 4. 读正文 -> 编辑保存：带版本号，版本号随之更新，并写入正文缓存 */
await store.loadBody(d);assert.equal(d.body.text,"旧内容");
await store.saveContent(d,"新内容");assert.deepEqual(api.puts.at(-1),["/documents/d1/content",{text:"新内容",expected_revision:0}]);
assert.equal(d.revision,1);assert.equal(d.body.text,"新内容");assert.equal(api.posts.at(-1)[0],"/documents/d1/extraction");
/* 5. 版本冲突：写操作返回 false，提示冲突并重新读取文档 */
d.revision=0;const ok=await store.saveContent(d,"过期内容");assert.equal(ok,false);assert.equal(store.message,"内容已被其他操作修改，请刷新后重试");
assert.equal(d.revision,1,"冲突后重新读取到最新版本号");
/* 6. 登录失效：收到 401 时清空会话并通知界面 */
api.failNext=Object.assign(new Error("登录已失效，请重新登录"),{status:401});await store.loadBody(d);
assert.equal(S.session,false);assert.equal(S.docs.length,0);
/* 7. 密码错误：不建立会话，错误原样抛给登录页 */
const store2=new Store(function(o){api.opts=o;return api});await assert.rejects(store2.login("owner","bad"),e=>e.message==="用户名或密码错误");assert.equal(store2.state.session,false);
console.log("test_store: PASS");
})().catch(e=>{console.error(e);process.exit(1)});
