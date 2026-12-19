/* EVA 数据层：保存界面需要的状态，负责所有后端读写。
   不直接操作界面；数据变化后通过 emit(事件) 通知控制器（workspace.js）。可以在 node 里用假 API 测试。 */
(function(root,factory){if(typeof module!=="undefined"&&module.exports)module.exports=factory();else root.EVAStore=factory();})(typeof globalThis!=="undefined"?globalThis:this,function(){
"use strict";
const enc=encodeURIComponent;
const M=typeof EVAModel!=="undefined"?EVAModel:require("./eva-model.js");
const errText=e=>e&&e.message?e.message:"操作失败";
function emptyIndex(){return {label:{favorites:"收藏文档",trash:"废纸篓",tags:"全部标签",pdf:"PDF 文档",smart:"智能分组",search:"搜索"},parent:{},icon:{favorites:"star",trash:"trash",tags:"tag",pdf:"pdf",smart:"clock",search:"search"},fixed:{favorites:1,trash:1,tags:1,pdf:1},dead:["smart","search"]}}
function revokePdf(d){if(d&&d.pdf)for(const u of d.pdf.urls.values())URL.revokeObjectURL(u)}
function makeDoc(info,libId){return {id:info.id,name:info.name,revision:info.revision,trashed:!!info.trashed,libraryId:info.library_id||libId,kind:M.kindOf(info.name),date:"—",groups:[],versions:[],tags:[],favorite:false,comment:"",rating:0,size:null,body:null,intel:null,pdf:null,pdfError:null,hydrated:false}}

class Store{
  constructor(Api){
    this.api=new Api({onUnauthorized:()=>{if(this.state.session){this.reset("登录已失效，请重新登录");this.emit("session")}}});
    this.state={session:false,username:"",libraries:[],library:null,tree:[],smartGroups:[],docs:[],members:new Map(),orders:new Map(),index:emptyIndex()};
    this.handlers={};this.message="";this.gen=0;this.writing=false;this.hydrating=new Map();
  }
  on(name,fn){this.handlers[name]=fn}
  emit(name){if(this.handlers[name])this.handlers[name]()}
  notify(message){this.message=message;this.emit("status")}
  reset(message){this.gen++;const s=this.state;for(const d of s.docs)revokePdf(d);s.session=false;s.library=null;s.tree=[];s.smartGroups=[];s.docs=[];s.members=new Map();s.orders=new Map();s.index=emptyIndex();this.message=message||"";this.writing=false}
  find(id){return this.state.docs.find(d=>d.id===id)}

  async login(username,password){
    await this.api.login(username,password);const s=this.state;s.session=true;s.username=username;s.libraries=await this.api.get("/libraries");
    if(!s.libraries.length){this.notify("当前账户没有可访问的资料库");this.emit("session");return}
    await this.openLibrary(s.libraries[0].id);
  }
  async logout(){try{await this.api.logout()}catch(e){/* 本地会话照常清除 */}this.reset("");this.emit("session")}

  async openLibrary(id){
    const s=this.state,t=++this.gen;this.writing=false;for(const d of s.docs)revokePdf(d);
    s.docs=[];s.members=new Map();s.orders=new Map();
    const lib=s.libraries.find(x=>x.id===id)||s.libraries[0];
    try{
      const [rows,smart]=await Promise.all([this.api.get(`/libraries/${enc(lib.id)}/tree`),this.api.get(`/libraries/${enc(lib.id)}/smart-groups`)]);
      if(t!==this.gen)return;
      s.library=lib;s.tree=rows;s.smartGroups=smart;await this.refreshDocs(t);if(t!==this.gen)return;
      this.buildIndex();this.notify(s.library.role==="reader"?"已连接（只读）":"已连接本地后端");
      this.emit("session");this.emit("change");this.hydrateAll();this.loadSmartCounts(t);
    }catch(e){if(t===this.gen){this.notify(errText(e));this.emit("session");this.emit("change")}}
  }
  buildIndex(){const s=this.state,idx=s.index=emptyIndex();if(!s.library)return;M.index([M.libraryNode(s.library,s.tree)],idx);
    for(const g of s.smartGroups){const k=M.SMART+g.id;idx.label[k]=g.name;idx.parent[k]="smart";idx.icon[k]="clock"}}

  /* 列表接口只返回 id/名称/版本；标签、收藏、所在分组要逐个文档读取，所以先汇总再“补水”。 */
  async refreshDocs(ticket){
    const s=this.state,t=ticket===undefined?this.gen:ticket;if(!s.library)return;
    const lists=await Promise.all([this.api.get(`/libraries/${enc(s.library.id)}/trash`),...s.tree.map(g=>this.api.get(`/groups/${enc(g.id)}/documents`))]);
    if(t!==this.gen)return;
    const merged=new Map();for(const list of lists)for(const info of list)if(info&&!merged.has(info.id))merged.set(info.id,info);
    const old=new Map(s.docs.map(d=>[d.id,d]));
    s.docs=[...merged.values()].map(info=>{const prev=old.get(info.id);if(prev&&prev.revision===info.revision){prev.name=info.name;prev.trashed=!!info.trashed;return prev}return makeDoc(info,s.library.id)});
  }
  hydrate(id){
    const d=this.find(id);if(!d||d.trashed)return Promise.resolve();
    const key=id+":"+d.revision+"@"+this.gen,running=this.hydrating.get(key);if(running)return running;
    const t=this.gen;
    const job=(async()=>{try{
      const [det,org]=await Promise.all([this.api.get(`/documents/${enc(id)}/details`),this.api.get(`/documents/${enc(id)}/organization`)]);
      if(t!==this.gen||this.find(id)!==d)return;
      Object.assign(d,{name:det.document.name,revision:det.document.revision,groups:det.placements.map(p=>({id:p.id,name:p.name})),versions:det.versions,tags:org.tags,favorite:org.favorite,comment:org.comment,rating:org.rating,hydrated:true});
      await this.sizeOf(d,t);
    }catch(e){if(t===this.gen&&e.status!==404)this.notify(errText(e))}})().finally(()=>this.hydrating.delete(key));
    this.hydrating.set(key,job);return job;
  }
  async hydrateAll(){
    const t=this.gen,ids=this.state.docs.filter(d=>!d.trashed&&!d.hydrated).map(d=>d.id);
    for(let i=0;i<ids.length;i+=6){await Promise.all(ids.slice(i,i+6).map(id=>this.hydrate(id)));if(t===this.gen&&this.state.session)this.emit("change")}
  }
  /* 后端没有单独的“大小”字段；用 Range 请求只取 1 字节，从 Content-Range 里读出总长度。 */
  async sizeOf(d,t){
    try{const r=await this.api.get(`/documents/${enc(d.id)}/content`,{raw:true,headers:{Range:"bytes=0-0"}});
      if(t!==this.gen||!this.state.docs.includes(d))return;
      const n=M.parseContentRange(r.headers.get("Content-Range"));if(n!==null){d.size=M.formatSize(n);this.emit("grid")}}
    catch(e){/* 读不到大小时留空 */}
  }
  async loadSmartCounts(t){
    for(const g of this.state.smartGroups){const k=M.SMART+g.id;
      try{const r=await this.api.get(`/smart-groups/${enc(g.id)}/results?limit=100`);if(t!==this.gen)return;
        this.state.members.set(k,new Set(r.results.map(x=>x.id)));this.state.orders.set(k,r.results.map(x=>x.id))}
      catch(e){if(t===this.gen)this.notify(errText(e))}}
    if(t===this.gen)this.emit("sidebar");
  }
  /* 简单搜索框按“字面量”搜索：给关键词加双引号，避免被当成 AND / OR / 括号语法。 */
  async runSearch(q){
    const t=this.gen,s=this.state;if(!s.library||!q)return null;
    try{
      const r=await this.api.post("/search",{query:'"'+q.replace(/["\\]/g,"\\$&")+'"',library_id:s.library.id,limit:100});if(t!==this.gen)return null;
      const key=M.SEARCH+encodeURIComponent(q);
      for(const k of [...s.members.keys()])if(k.startsWith(M.SEARCH)){s.members.delete(k);s.orders.delete(k)}
      s.members.set(key,new Set(r.results.map(x=>x.id)));s.orders.set(key,r.results.map(x=>x.id));
      s.index.label[key]="搜索“"+q+"”";s.index.parent[key]="search";s.index.icon[key]="search";
      this.notify(r.total>r.results.length?`找到 ${r.total} 个结果，显示前 ${r.results.length} 个`:`找到 ${r.total} 个结果`);
      return key;
    }catch(e){this.notify(errText(e));return null}
  }

  /* 正文：优先用后端提取结果（支持 PDF/Office 等）；提取不支持的纯文本类型退回读取原文。 */
  async loadBody(d){
    const t=this.gen;d.body={state:"LOADING",text:""};this.emit("reader");
    try{
      let r=null;try{r=await this.api.get(`/documents/${enc(d.id)}/extraction`)}catch(e){if(e.status!==404&&e.status!==400)throw e}
      if(t!==this.gen||this.find(d.id)!==d)return;
      let text=null,state=r?r.state:"UNSUPPORTED",mime=r?r.mime:"";
      if(r&&(r.state==="READY"||r.state==="TRUNCATED"||r.state==="EMPTY"))text=r.text;
      else if(r&&r.state==="UNSUPPORTED"&&M.isTextLike(d.name)){
        try{const raw=await this.api.get(`/documents/${enc(d.id)}`);text=raw.text;state="RAW"}catch(e){if(e.status!==400&&e.status!==404)throw e}
      }
      if(t!==this.gen||this.find(d.id)!==d)return;
      d.body=text===null?{state,text:"",mime}:{state,text,mime};
    }catch(e){if(t===this.gen&&this.find(d.id)===d)d.body={state:"ERROR",text:"",message:errText(e)}}
    if(t===this.gen&&this.find(d.id)===d)this.emit("reader");
  }
  /* PDF：页面是带登录态的接口返回的 PNG，不能直接放进 <img>，所以先取回再转成 blob 地址，按需加载。 */
  async loadPdf(d){
    const t=this.gen;
    try{const info=await this.api.get(`/documents/${enc(d.id)}/pdf`);if(t!==this.gen||this.find(d.id)!==d)return;
      revokePdf(d);d.pdf={revision:info.revision,pages:info.pages,urls:new Map(),pending:new Set(),annots:null};this.emit("reader");this.loadAnnots(d)}
    catch(e){if(t===this.gen&&this.find(d.id)===d){d.pdfError=errText(e);this.emit("reader")}}
  }
  async loadPage(d,n){
    const pdf=d.pdf;if(!pdf||pdf.urls.has(n)||pdf.pending.has(n))return;pdf.pending.add(n);const t=this.gen;
    try{const r=await this.api.get(`/documents/${enc(d.id)}/pdf/pages/${n}?revision=${pdf.revision}`,{raw:true});if(t!==this.gen)return;pdf.urls.set(n,URL.createObjectURL(r.blob))}
    catch(e){if(t===this.gen)this.notify(errText(e))}finally{pdf.pending.delete(n)}
    if(t===this.gen)this.emit("page");
  }
  async loadAnnots(d){
    const t=this.gen;
    try{const list=await this.api.get(`/documents/${enc(d.id)}/pdf/annotations?revision=${d.pdf.revision}`);if(t!==this.gen||this.find(d.id)!==d||!d.pdf)return;d.pdf.annots=list;this.emit("reader")}
    catch(e){if(t===this.gen)this.notify(errText(e))}
  }
  async addAnnot(d,page,rect){
    const ok=await this.write("正在添加标注",async()=>{const row=await this.api.post(`/documents/${enc(d.id)}/pdf/annotations`,{expected_revision:d.pdf.revision,page,kind:"highlight",x:rect.x,y:rect.y,w:rect.w,h:rect.h,note:""});d.pdf.annots.push(row)});
    if(ok){this.notify("已添加标注");this.emit("reader")}
  }
  async removeAnnot(d,aid){
    const ok=await this.write("正在删除标注",async()=>{await this.api.del(`/documents/${enc(d.id)}/pdf/annotations/${enc(aid)}?revision=${d.pdf.revision}`);d.pdf.annots=d.pdf.annots.filter(a=>a.id!==aid)});
    if(ok){this.notify("已删除标注");this.emit("reader")}
  }
  async loadIntel(d){
    const t=this.gen;d.intel={loading:true};this.emit("inspector");
    try{const r=await this.api.get(`/documents/${enc(d.id)}/intelligence?limit=10`);if(t!==this.gen||this.find(d.id)!==d)return;d.intel=r}
    catch(e){if(t===this.gen&&this.find(d.id)===d)d.intel={loading:false,error:errText(e)}}
    if(t===this.gen&&this.find(d.id)===d)this.emit("inspector");
  }

  /* 所有写操作共用一个入口：同一时间只允许一个写操作，统一提示错误，版本冲突时重新读取文档。 */
  async write(label,fn){
    if(this.writing)return false;this.writing=true;this.notify(label+"…");
    try{await fn();return true}
    catch(e){this.notify(errText(e));if(e&&e.status===409){const d=this.pending;if(d)await this.hydrate(d.id);this.emit("change")}return false}
    finally{this.writing=false}
  }
  async setTags(d,tags){
    const vals=[...new Set(tags.map(t=>String(t).trim()).filter(Boolean))];
    if(vals.length>100||vals.some(t=>t.length>128))return this.notify("标签最多 100 个，每个不超过 128 字");
    const ok=await this.write("正在保存标签",async()=>{const r=await this.api.put(`/documents/${enc(d.id)}/tags`,{tags:vals});d.tags=r.tags});
    if(ok){this.notify("标签已更新");this.emit("change")}
  }
  async toggleFavorite(d){
    const ok=await this.write("正在更新收藏",async()=>{const r=await this.api.put(`/documents/${enc(d.id)}/favorite`,{favorite:!d.favorite});d.favorite=r.favorite});
    if(ok){this.notify(d.favorite?"已收藏":"已取消收藏");this.emit("change")}
  }
  async rename(d,name){
    const ok=await this.write("正在重命名",async()=>{await this.api.put(`/documents/${enc(d.id)}/name`,{name});d.name=name});
    if(ok){this.notify("已重命名");this.emit("change")}
    return ok;
  }
  async setProperties(d,patch){
    const ok=await this.write("正在保存属性",async()=>{await this.api.put(`/documents/${enc(d.id)}/properties`,{comment:patch.comment===undefined?d.comment:patch.comment,rating:patch.rating===undefined?d.rating:patch.rating});Object.assign(d,patch)});
    if(ok)this.notify("属性已保存");
    return ok;
  }
  async saveContent(d,text){
    this.pending=d;
    const ok=await this.write("正在保存",async()=>{const r=await this.api.put(`/documents/${enc(d.id)}/content`,{text,expected_revision:d.revision});d.revision=r.revision;d.body={state:"READY",text};this.cacheText(d)});
    if(ok){this.notify("已保存（版本 "+d.revision+"）");this.emit("change")}
    return ok;
  }
  /* 写入正文缓存后，全文搜索才能找到正文内容。 */
  cacheText(d){return this.api.post(`/documents/${enc(d.id)}/extraction`).catch(()=>{})}
  async indexText(d){
    try{const r=await this.api.post(`/documents/${enc(d.id)}/extraction`);this.notify("正文缓存已更新（"+r.state+"）")}
    catch(e){this.notify(errText(e))}
  }
  /* 后端按文件名后缀选择正文解析器；没有后缀的笔记不会被索引，所以默认补上 .md。 */
  async createNote(name,text,groupId){
    let id=null;if(!M.extOf(name))name+=".md";
    const ok=await this.write("正在新建",async()=>{const r=await this.api.post("/documents",{library_id:this.state.library.id,group_id:groupId,name,text});id=r.id});
    if(ok&&id)await this.afterCreate(id);return ok?id:null;
  }
  async importFile(file,groupId){
    let id=null;
    const ok=await this.write("正在导入 "+file.name,async()=>{id=await this.api.upload({libraryId:this.state.library.id,groupId,file,onProgress:p=>this.notify("正在导入 "+file.name+" "+Math.round(p*100)+"%")})});
    if(ok&&id)await this.afterCreate(id);return ok?id:null;
  }
  async afterCreate(id){await this.refreshDocs();this.hydrate(id);this.cacheText({id});this.emit("change")}
  async createGroup(name,parentId){
    let id=null;
    const ok=await this.write("正在新建分组",async()=>{const r=await this.api.post(`/libraries/${enc(this.state.library.id)}/groups`,{name,parent_id:parentId||null});id=r.id;this.state.tree=await this.api.get(`/libraries/${enc(this.state.library.id)}/tree`)});
    if(ok){this.buildIndex();this.notify("已新建分组");this.emit("change")}
    return ok?id:null;
  }
  async renameGroup(gid,name){
    const ok=await this.write("正在重命名分组",async()=>{await this.api.put(`/groups/${enc(gid)}/name`,{name});await this.reloadPlacements()});
    if(ok){this.notify("已重命名分组");this.emit("change")}
  }
  async reloadPlacements(){const s=this.state;s.tree=await this.api.get(`/libraries/${enc(s.library.id)}/tree`);this.buildIndex();await this.refreshDocs();for(const d of s.docs)d.hydrated=false;await this.hydrateAll()}
  async trashDoc(d){
    if(!d.groups.length)await this.hydrate(d.id);
    const ok=await this.write("正在移至废纸篓",async()=>{for(const p of [...d.groups])await this.api.del(`/documents/${enc(d.id)}/placements/${enc(p.id)}`)});
    if(ok){await this.refreshDocs();this.notify("已移至废纸篓");this.emit("change")}
  }
  async restoreDoc(d,groupId){
    const ok=await this.write("正在恢复",async()=>{await this.api.post(`/documents/${enc(d.id)}/restore`,{group_id:groupId})});
    if(ok){await this.refreshDocs();await this.hydrate(d.id);this.notify("已恢复到分组");this.emit("change")}
  }
  async moveDoc(d,source,target){
    const ok=await this.write("正在移动",async()=>{await this.api.post(`/documents/${enc(d.id)}/move`,{source_group_id:source,target_group_id:target});d.hydrated=false;await this.hydrate(d.id)});
    if(ok){this.notify("已移动");this.emit("change")}
  }
  async replicateDoc(d,groupId){
    const ok=await this.write("正在添加引用",async()=>{await this.api.post(`/documents/${enc(d.id)}/replicate`,{group_id:groupId});d.hydrated=false;await this.hydrate(d.id)});
    if(ok){this.notify("已添加引用");this.emit("change")}
  }
  async duplicateDoc(d,groupId){
    let id=null;
    const ok=await this.write("正在创建副本",async()=>{const r=await this.api.post(`/documents/${enc(d.id)}/duplicate`,{group_id:groupId});id=r.id});
    if(ok&&id)await this.afterCreate(id);return ok?id:null;
  }
  /* PDF OCR 单页。后端 revision 必须与 PDF 一致。返回 {revision, page, text?} */
  async ocrPage(d,page,lang="eng"){
    if(!d.pdf)throw new Error("先加载 PDF 才能 OCR");
    let r=null;const ok=await this.write("正在 OCR 第 "+(page+1)+" 页",async()=>{r=await this.api.post(`/documents/${enc(d.id)}/pdf/pages/${page}/ocr?revision=${d.pdf.revision}&lang=${lang}`,{})});
    if(ok&&r){this.notify("OCR 完成："+(r.text?String(r.text.length)+" 个字符":"无文本"))}
    return ok?r:null;
  }
  /* 分组操作：移动分组到新父分组（parentId=null 表示资料库顶层） */
  async moveGroup(gid,parentId){
    const ok=await this.write("正在移动分组",async()=>{await this.api.put(`/groups/${enc(gid)}/parent`,{parent_id:parentId});await this.reloadPlacements()});
    if(ok){this.notify("已移动分组");this.emit("change")}
    return ok;
  }
  /* 智能分组 CRUD */
  async createSmartGroup(name,query){
    let id=null;const ok=await this.write("正在新建智能分组",async()=>{const r=await this.api.post(`/libraries/${enc(this.state.library.id)}/smart-groups`,{name,query});id=r.id});
    if(ok&&id){
      this.state.smartGroups=await this.api.get(`/libraries/${enc(this.state.library.id)}/smart-groups`);this.buildIndex();await this.loadSmartCounts(this.gen);this.notify("已新建智能分组");this.emit("sidebar")
    }
    return ok?id:null;
  }
  async updateSmartGroup(gid,name,query){
    const cur=this.state.smartGroups.find(g=>g.id===gid);if(!cur)return null;
    const ok=await this.write("正在更新智能分组",async()=>{await this.api.put(`/smart-groups/${enc(gid)}`,{name,query,expected_revision:cur.revision})});
    if(ok){
      this.state.smartGroups=await this.api.get(`/libraries/${enc(this.state.library.id)}/smart-groups`);this.buildIndex();
      const k=M.SMART+gid;if(this.state.members.has(k)){const r=await this.api.get(`/smart-groups/${enc(gid)}/results?limit=100`);this.state.members.set(k,new Set(r.results.map(x=>x.id)));this.state.orders.set(k,r.results.map(x=>x.id))}
      this.notify("智能分组已更新");this.emit("sidebar");this.emit("change")
    }
    return ok;
  }
  async deleteSmartGroup(gid){
    const cur=this.state.smartGroups.find(g=>g.id===gid);if(!cur)return false;
    const ok=await this.write("正在删除智能分组",async()=>{await this.api.del(`/smart-groups/${enc(gid)}?expected_revision=${cur.revision}`)});
    if(ok){
      this.state.smartGroups=this.state.smartGroups.filter(g=>g.id!==gid);const k=M.SMART+gid;this.state.members.delete(k);this.state.orders.delete(k);delete this.state.index.label[k];delete this.state.index.parent[k];delete this.state.index.icon[k];
      this.notify("智能分组已删除");this.emit("sidebar");this.emit("change")
    }
    return ok;
  }
}
return {Store,emptyIndex,makeDoc};
});
