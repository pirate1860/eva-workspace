import {validAppearance,type Appearance} from "./appearance";
import {excerpt,snapshot,type Excerpt,type Snapshot} from "./research-state";
import {matches} from "./pdf-state";
import {pdfInitial,pdfReduce,fixtureId,type PdfState} from "./pdf-state";
import documents from "./documents.json";
import {decodeCatalog,type CatalogDoc} from "./catalog";
import {cleanMetadata,decodeReceipt,sameMetadata,type MetadataReceipt} from "./remote-metadata";
import {decodeReading,readingOf,type ReadingReceipt} from "./remote-reading";
import {decodeResearch,mergeResearch,type ResearchReceipt} from "./remote-research";
export type Metadata={name:string;tags:string[];rating:number;favorite:boolean;comment:string};
export type Doc=typeof documents[number]&{rating:number;comment:string};
export const groups:Record<string,string>={projects:"研究项目",all:"研究资料库",inbox:"全局收件箱",references:"参考资料",favorites:"收藏文档",recent:"最近修改",pdf:"PDF 文档"};
export type Layout="list"|"stack"|"columns";
export type SplitKey="side"|"ins"|"stack"|"columns";
export const splitDefaults={side:18.472,ins:23.333,stack:52,columns:40};
export const splitLimits:Record<SplitKey,[number,number]>={side:[12,28],ins:[16,32],stack:[25,70],columns:[25,65]};
export function splitValue(key:SplitKey,value:number){const [lo,hi]=splitLimits[key];return Math.round(Math.max(lo,Math.min(hi,value))*1000)/1000}
export type WindowPrefs={layout:Layout;side:boolean;ins:boolean;focus:boolean;sizes:Record<SplitKey,number>};
export type RemotePending={id:string;mode:"load"|"save";before:Metadata;revision:number|null};
export type State={remoteStages:Record<string,MetadataReceipt>;researchRevision:number|null;researchPending:{mode:"load"|"save";before:Snapshot;revision:number|null}|null;researchStage:ResearchReceipt|null;researchNotice:string;readingStage:ReadingReceipt|null;readingRemote:boolean;readingRevision:number|null;readingPending:{mode:"load"|"save";before:PdfState;revision:number|null}|null;readingNotice:string;remoteLoads:Record<string,number>;remotePending:RemotePending|null;remoteRevisions:Record<string,number>;remoteNotices:Record<string,string>;catalog:CatalogDoc[];catalogStatus:"local"|"loading"|"remote"|"error";group:string;selected:string|null;query:string;pdf:PdfState;excerpts:Excerpt[];source:Excerpt|null;inspector:"info"|"research";exchange:boolean;notice:string;collapsed:string[];sideQuery:string;sort:SortKey|null;direction:"asc"|"desc";findOpen:boolean;metadata:Record<string,Metadata>;metadataNotice:string;window:WindowPrefs;windowNotice:string;appearance:Appearance};
export type SortKey="name"|"date"|"kind"|"size";
export type Action={type:"remoteResolve";id:string;choice:"remote"|"local"|"cancel"}|{type:"researchStart";mode:"load"|"save"}|{type:"researchDone";mode:"load"|"save";value:unknown}|{type:"researchError";mode:"load"|"save";conflict:boolean}|{type:"researchResolve";choice:"remote"|"local"|"merge"|"cancel"}|{type:"readingStart";mode:"load"|"save"}|{type:"readingDone";mode:"load"|"save";value:unknown}|{type:"readingError";mode:"load"|"save";conflict:boolean}|{type:"readingResolve";choice:"remote"|"local"|"cancel"}|{type:"readingLocal"}|{type:"readingAssetError"}|{type:"remoteStart";id:string;mode:"load"|"save"}|{type:"remoteDone";id:string;mode:"load"|"save";value:unknown}|{type:"remoteError";id:string;mode:"load"|"save";conflict:boolean}|{type:"catalogStart"}|{type:"catalogError"}|{type:"catalogLoaded";value:unknown}|{type:"resize";key:SplitKey;value:number}|{type:"resetSizes"}|{type:"appearance";value:Appearance}|{type:"layout";value:Layout}|{type:"panel";value:"side"|"ins"|"focus"}|{type:"windowNotice";value:string}|{type:"restoreWorkspace";value:unknown}|{type:"metadata";id:string;patch:Partial<Metadata>}|{type:"findOpen";value:boolean}|{type:"sort"|"sortMode";value:string}|{type:"edge";value:"first"|"last"}|{type:"collapse"|"sideQuery";value:string}|{type:"restore";snapshot:Snapshot}|{type:"notice";value:string}|{type:"inspector";value:"info"|"research"}|{type:"exchange"}|{type:"saveHit"}|{type:"removeExcerpt";id:string}|{type:"locateExcerpt";id:string}|{type:"pdf";action:string;value:string|number}|{type:"group"|"select"|"query";value:string}|{type:"step";value:number};
export const initial:State={remoteStages:{},researchRevision:null,researchPending:null,researchStage:null,researchNotice:"先读取服务摘录版本",readingStage:null,readingRemote:false,readingRevision:null,readingPending:null,readingNotice:"本地 PDF 资源",remoteLoads:{},remotePending:null,remoteRevisions:{},remoteNotices:{},catalog:documents,catalogStatus:"local",group:"projects",selected:"d02",query:"",pdf:pdfInitial,excerpts:[],source:null,inspector:"research",exchange:false,notice:"本地快照未保存",collapsed:[],sideQuery:"",sort:null,direction:"asc",findOpen:false,metadata:{},metadataNotice:"",window:{layout:"stack",side:true,ins:true,focus:false,sizes:{...splitDefaults}},windowNotice:"",appearance:"light"};
export function visible(s:State):Doc[]{
 const q=s.query.trim().toLowerCase();
 const rows=s.catalog.map(d=>({...d,...s.metadata[d.id],rating:s.metadata[d.id]?.rating??0,comment:s.metadata[d.id]?.comment??""})).filter(d=>(s.group==="all"||s.group==="recent"||s.group==="favorites"&&d.favorite||s.group==="pdf"&&d.kind==="PDF"||d.group===s.group)&&(!q||[d.name,d.body,...d.tags].some(x=>x.toLowerCase().includes(q))));
 const key=s.sort??(s.group==="recent"?"date":null);
 if(!key)return rows;
 const direction=s.sort?s.direction:"desc";
 return rows.sort((a,b)=>{
  const cmp=key==="size"?sizeBytes(a.size)-sizeBytes(b.size):key==="date"?a.date.localeCompare(b.date):a[key].localeCompare(b[key],"zh-CN",{numeric:true});
  return (direction==="asc"?cmp:-cmp)||a.id.localeCompare(b.id);
 });
}
export function sizeBytes(value:string):number{
 const m=/^(\d+(?:\.\d+)?) (B|KB|MB|GB)$/.exec(value);
 return m?Number(m[1])*({B:1,KB:1024,MB:1048576,GB:1073741824}[m[2] as "B"|"KB"|"MB"|"GB"]):0;
}
export function active(s:State){return visible(s).find(d=>d.id===s.selected)??null}
export function metadataOf(s:State,id:string):Metadata|null{
 const d=s.catalog.find(x=>x.id===id);if(!d)return null;
 return s.metadata[id]??{name:d.name,tags:d.tags,rating:0,favorite:d.favorite,comment:""};
}
export function reduce(s:State,a:Action):State{
 if(a.type==="researchStart"){
  if(s.selected!==fixtureId||s.researchPending||a.mode==="save"&&(s.researchRevision===null||s.researchStage))return s;
  return {...s,researchStage:null,researchPending:{mode:a.mode,before:snapshot(s.excerpts,s.pdf),revision:s.researchRevision},researchRevision:null,researchNotice:a.mode==="load"?"正在读取服务摘录…":"正在保存研究快照…"};
 }
 if(a.type==="researchDone"||a.type==="researchError"){
  const pending=s.researchPending;if(!pending||pending.mode!==a.mode)return s;
  const next={...s,researchPending:null,researchRevision:null,researchStage:null};
  const fail=(researchNotice:string)=>({...next,researchNotice});
  if(a.type==="researchError")return fail(a.conflict?"摘录版本冲突 · 本地保留，重新读取比较":"请求结果未确认 · 本地保留，重新读取");
  try{
   const receipt=decodeResearch(a.value);
   if(a.mode==="load")return {...next,researchStage:receipt,researchNotice:"已读取 r"+receipt.revision+" · 请选择保留哪一组摘录"};
   if(pending.revision===null||receipt.revision!==pending.revision+1||JSON.stringify(receipt.snapshot)!==JSON.stringify(pending.before))return fail("保存回执无效 · 重新读取");
   return {...next,researchRevision:receipt.revision,researchNotice:JSON.stringify(snapshot(s.excerpts,s.pdf))===JSON.stringify(pending.before)?"研究快照已保存 · r"+receipt.revision:"旧快照已保存 · 新修改待保存"};
  }catch{return fail("服务摘录格式或身份无效 · 本地保留")}
 }
 if(a.type==="researchResolve"){
  if(s.selected!==fixtureId||s.researchPending||!s.researchStage)return s;
  const stage=s.researchStage;
  if(a.choice==="cancel")return {...s,researchStage:null,researchRevision:null,researchNotice:"已取消比较 · 本地保留"};
  if(a.choice==="merge"){
   try{
    const merged=mergeResearch(s.excerpts,stage.snapshot?.excerpts??[],s.pdf);
    return {...s,researchStage:null,researchRevision:stage.revision,excerpts:merged.excerpts,source:null,researchNotice:"已合并 "+merged.excerpts.length+" 条摘录 · 待显式保存"};
   }catch{return {...s,researchNotice:"合并失败 · 原摘录及比较保留"}}
  }
  return {...s,researchStage:null,researchRevision:stage.revision,excerpts:a.choice==="remote"?stage.snapshot?.excerpts??[]:s.excerpts,source:a.choice==="remote"?null:s.source,researchNotice:a.choice==="remote"?"已采用服务摘录 · r"+stage.revision:"保留本地摘录 · 待显式保存"};
 }
 if(a.type==="readingStart"){
  if(s.selected!==fixtureId||s.readingPending||a.mode==="save"&&(s.readingRevision===null||s.readingStage!==null))return s;
  return {...s,readingStage:null,readingPending:{mode:a.mode,before:{...s.pdf},revision:s.readingRevision},readingNotice:a.mode==="load"?"正在读取服务阅读状态…":"正在保存阅读状态…"};
 }
 if(a.type==="readingLocal")return s.readingPending?s:{...s,readingStage:null,readingRemote:false,readingRevision:null,readingNotice:"本地 PDF 资源"};
 if(a.type==="readingAssetError")return s.readingRemote?{...s,readingNotice:"服务页面资源加载失败 · 可切回本地"}:s;
 if(a.type==="readingDone"||a.type==="readingError"){
  const pending=s.readingPending;if(!pending||pending.mode!==a.mode)return s;
  const next={...s,readingPending:null};
  const fail=(readingNotice:string)=>({...next,readingRevision:null,readingNotice});
  if(a.type==="readingError")return fail(a.conflict?"阅读版本冲突 · 本地状态保留，请重新读取":"服务请求失败 · 请重新读取");
  try{
   const receipt=decodeReading(a.value);
   if(a.mode==="save"){
    if(pending.revision===null||receipt.revision!==pending.revision+1||JSON.stringify(receipt.reading)!==JSON.stringify(readingOf(pending.before)))return fail("保存回执无效");
    return {...next,readingRevision:receipt.revision,readingNotice:JSON.stringify(readingOf(s.pdf))===JSON.stringify(receipt.reading)?"阅读状态已保存 · r"+receipt.revision:"旧阅读状态已保存 · 新状态待保存"};
   }
   if(JSON.stringify(s.pdf)!==JSON.stringify(pending.before))return fail("读取期间阅读状态已变化 · 未覆盖");
   if(JSON.stringify(readingOf(s.pdf))!==JSON.stringify(receipt.reading))return {...next,readingStage:receipt,readingRevision:null,readingNotice:"阅读状态有差异 · 请比较"};
   return {...next,readingRemote:true,readingRevision:receipt.revision,readingNotice:"服务清单已核验 · r"+receipt.revision};
  }catch{return fail("资源身份或阅读回执无效")}
 }

 if(a.type==="readingResolve"){
  const stage=s.readingStage;
  if(!stage||s.readingPending||s.selected!==fixtureId)return s;
  if(a.choice==="cancel")return {...s,readingStage:null,readingRevision:null,readingNotice:"已取消比较 · 本地阅读保留"};
  if(a.choice==="local")return {...s,readingStage:null,readingRemote:true,readingRevision:stage.revision,readingNotice:"保留本地阅读 · 待显式保存"};
  return {...s,readingStage:null,readingRemote:true,readingRevision:stage.revision,pdf:{...pdfInitial,...stage.reading},source:null,readingNotice:"服务清单已核验 · r"+stage.revision};
 }
 if(a.type==="remoteStart"){
  if(s.remotePending||active(s)?.id!==a.id)return s;
  const before=metadataOf(s,a.id),revision=s.remoteRevisions[a.id]??null;
  if(!before||a.mode==="save"&&(revision===null||s.remoteStages[a.id]))return s;
  try{const remoteStages={...s.remoteStages};delete remoteStages[a.id];return {...s,remoteStages,remotePending:{id:a.id,mode:a.mode,before:cleanMetadata(before),revision},remoteNotices:{...s.remoteNotices,[a.id]:a.mode==="load"?"正在读取…":"正在保存…"}}}catch{return {...s,remoteNotices:{...s.remoteNotices,[a.id]:"属性格式无效"}}}
 }
 if(a.type==="remoteDone"||a.type==="remoteError"){
  const pending=s.remotePending;if(!pending||pending.id!==a.id||pending.mode!==a.mode)return s;
  const revisions={...s.remoteRevisions};const next={...s,remotePending:null,remoteRevisions:revisions};
  const fail=(message:string)=>{delete revisions[a.id];return {...next,remoteNotices:{...s.remoteNotices,[a.id]:message}}};
  if(a.type==="remoteError")return fail(a.conflict?"版本冲突 · 本地修改保留，请重新读取":"请求失败 · 请重新读取确认服务状态");
  try{
   const receipt=decodeReceipt(a.value,a.id),current=metadataOf(s,a.id);
   if(!current)return fail("目录已变化 · 请重新读取");
   if(a.mode==="save"){
    if(pending.revision===null||receipt.revision!==pending.revision+1||!sameMetadata(receipt.metadata,pending.before))return fail("保存回执无效 · 请重新读取");
    revisions[a.id]=receipt.revision;
    return {...next,remoteNotices:{...s.remoteNotices,[a.id]:sameMetadata(current,pending.before)?"服务属性已保存 · r"+receipt.revision:"旧版本已保存 · 新的本地修改待保存"}};
   }
   if(!sameMetadata(current,receipt.metadata)){
    delete revisions[a.id];
    return {...next,remoteStages:{...s.remoteStages,[a.id]:receipt},remoteNotices:{...s.remoteNotices,[a.id]:"服务属性有差异 · 未覆盖本地，请比较"}};
   }
   revisions[a.id]=receipt.revision;
   return {...next,remoteNotices:{...s.remoteNotices,[a.id]:"服务属性已读取 · r"+receipt.revision}};

  }catch{return fail("服务回执无效 · 请重新读取")}
 }

 if(a.type==="remoteResolve"){
  const stage=s.remoteStages[a.id];if(!stage||s.remotePending||active(s)?.id!==a.id)return s;
  const remoteStages={...s.remoteStages};delete remoteStages[a.id];
  const remoteRevisions={...s.remoteRevisions};delete remoteRevisions[a.id];
  if(a.choice==="cancel")return {...s,remoteStages,remoteRevisions,remoteNotices:{...s.remoteNotices,[a.id]:"已取消比较 · 本地保留"}};
  remoteRevisions[a.id]=stage.revision;
  const next={...s,remoteStages,remoteRevisions,remoteNotices:{...s.remoteNotices,[a.id]:a.choice==="remote"?"服务属性已读取 · r"+stage.revision:"保留本地属性 · 待显式保存"}};
  if(a.choice==="local")return next;
  const updated={...next,remoteLoads:{...s.remoteLoads,[a.id]:(s.remoteLoads[a.id]??0)+1},metadata:{...s.metadata,[a.id]:stage.metadata}};
  return {...updated,selected:active(updated)?.id??visible(updated)[0]?.id??null};
 }
 if(a.type==="catalogStart")return {...s,catalogStatus:"loading"};
 if(a.type==="catalogError")return s.catalogStatus==="loading"?{...s,catalogStatus:"error"}:s;
 if(a.type==="catalogLoaded"){
  if(s.catalogStatus!=="loading")return s;
  try{const catalog=decodeCatalog(a.value);const ids=new Set(catalog.map(d=>d.id));const next:State={...s,catalog,catalogStatus:"remote",remoteStages:Object.fromEntries(Object.entries(s.remoteStages).filter(([id])=>ids.has(id))),remoteRevisions:Object.fromEntries(Object.entries(s.remoteRevisions).filter(([id])=>ids.has(id)))};return {...next,selected:active(next)?.id??visible(next)[0]?.id??null}}catch{return {...s,catalogStatus:"error"}}
 }
 if(a.type==="resetSizes")return {...s,window:{...s.window,sizes:{...splitDefaults}}};
 if(a.type==="resize"){
  if(!Object.hasOwn(splitLimits,a.key)||!Number.isFinite(a.value)||s.window.focus||a.key==="side"&&!s.window.side||a.key==="ins"&&!s.window.ins||((a.key==="stack"||a.key==="columns")&&s.window.layout!==a.key))return s;
  return {...s,window:{...s.window,sizes:{...s.window.sizes,[a.key]:splitValue(a.key,a.value)}}};
 }
 if(a.type==="appearance")return validAppearance(a.value)?{...s,appearance:a.value}:s;
 if(a.type==="layout")return ["list","stack","columns"].includes(a.value)?{...s,window:{...s.window,layout:a.value,focus:false}}:s;
 if(a.type==="panel")return ["side","ins","focus"].includes(a.value)?{...s,window:{...s.window,[a.value]:!s.window[a.value]}}:s;
 if(a.type==="windowNotice")return {...s,windowNotice:a.value};
 if(a.type==="restoreWorkspace"){
  if(s.remotePending)return {...s,windowNotice:"服务请求进行中，请稍后恢复"};
  try{const restored=decodeWorkspace(a.value);const next={...s,...restored,remoteStages:{},remoteRevisions:{},remoteNotices:{},windowNotice:"已恢复工作台与属性"};return {...next,selected:active(next)?.id??visible(next)[0]?.id??null}}catch{return {...s,windowNotice:"恢复失败：工作台快照无效"}}
 }
 if(a.type==="metadata"){
  const doc=active(s);if(!doc||doc.id!==a.id)return s;
  const patch=a.patch;
  const name=patch.name===undefined?doc.name:typeof patch.name==="string"?patch.name.trim():"";
  const tags=patch.tags===undefined?doc.tags:Array.isArray(patch.tags)&&patch.tags.every(t=>typeof t==="string")?[...new Set(patch.tags.map(t=>t.trim()).filter(Boolean))]:null;
  const rating=patch.rating??doc.rating, favorite=patch.favorite??doc.favorite, comment=patch.comment??doc.comment;
  if(!name||name.length>160||!tags||tags.length>20||tags.some(t=>t.length>40)||!Number.isInteger(rating)||rating<0||rating>5||typeof favorite!=="boolean"||typeof comment!=="string"||comment.length>1000)return {...s,metadataNotice:"属性无效：请检查名称、标签、评分及备注长度"};
  const next={...s,remoteNotices:{...s.remoteNotices,[doc.id]:"本地属性已应用 · 待服务保存"},metadata:{...s.metadata,[doc.id]:{name,tags,rating,favorite,comment}},metadataNotice:"属性已更新（待保存）"};
  return {...next,selected:active(next)?.id??visible(next)[0]?.id??null};
 }
 if(a.type==="findOpen")return s.selected===fixtureId?{...s,findOpen:a.value}:s;
 if(a.type==="sortMode"&&a.value==="default")return {...s,sort:null,direction:"asc"};
 if(a.type==="sort"||a.type==="sortMode"){
  if(!["name","date","kind","size"].includes(a.value))return s;
  const current=s.sort??(s.group==="recent"?"date":null);
  const dir=s.sort?s.direction:"desc";
  return {...s,sort:a.value as SortKey,direction:a.type==="sort"&&current===a.value?(dir==="asc"?"desc":"asc"):a.value==="date"?"desc":"asc"};
 }
 if(a.type==="edge"){const rows=visible(s);return {...s,selected:(a.value==="first"?rows[0]:rows[rows.length-1])?.id??null}}
 if(a.type==="sideQuery")return {...s,sideQuery:a.value.slice(0,120)};
 if(a.type==="collapse")return collapseKeys.includes(a.value)?{...s,collapsed:s.collapsed.includes(a.value)?s.collapsed.filter(k=>k!==a.value):[...s.collapsed,a.value]}:s;
 if(a.type==="notice")return {...s,notice:a.value};
 if(a.type==="restore")return s.researchPending||s.readingPending?{...s,notice:"研究或阅读请求进行中，请稍后恢复"}:{...s,researchRevision:null,researchStage:null,researchNotice:"本地恢复 · 重新读取服务摘录",readingStage:null,readingRevision:null,readingNotice:"本地快照已恢复 · 重新读取服务版本后可保存",excerpts:a.snapshot.excerpts,pdf:{...pdfInitial,...a.snapshot.reading},source:null,notice:"已恢复本地快照"};
 if(a.type==="inspector")return {...s,inspector:a.value};
 if(a.type==="exchange")return {...s,exchange:!s.exchange};
 if(a.type==="saveHit"){
  if(s.selected!==fixtureId)return s;
  const hit=matches(s.pdf.query)[s.pdf.hit];if(!hit||hit.page!==s.pdf.page)return s;
  const e=excerpt(hit.page,hit.line,hit.word);
  return s.excerpts.some(x=>x.id===e.id)?s:{...s,excerpts:[...s.excerpts,e],researchNotice:"本地摘录已修改 · 待保存"};
 }
 if(a.type==="removeExcerpt")return s.selected===fixtureId?{...s,excerpts:s.excerpts.filter(e=>e.id!==a.id),researchNotice:"本地摘录已修改 · 待保存",source:s.source?.id===a.id?null:s.source}:s;
 if(a.type==="locateExcerpt"){const e=s.excerpts.find(x=>x.id===a.id);return s.selected===fixtureId&&e?{...s,readingNotice:s.readingRevision!==null?"阅读位置已变化 · 待保存":s.readingNotice,source:e,pdf:{...s.pdf,page:e.page,query:"",hit:0}}:s;}
 if(a.type==="pdf"){
  if(s.selected!==fixtureId)return s;
  const pdf=pdfReduce(s.pdf,a.action,a.value);
  return {...s,source:null,pdf,readingNotice:s.readingRevision!==null&&JSON.stringify(readingOf(pdf))!==JSON.stringify(readingOf(s.pdf))?"阅读状态已变化 · 待保存":s.readingNotice};
 }
 if(a.type==="group"&&!Object.hasOwn(groups,a.value))return s;
 if(a.type==="select")return visible(s).some(d=>d.id===a.value)?{...s,selected:a.value}:s;
 if(a.type==="step"){const rows=visible(s),i=rows.findIndex(d=>d.id===s.selected);return {...s,selected:rows[Math.max(0,Math.min(rows.length-1,i+a.value))]?.id??null}}
 const next=a.type==="group"?{...s,group:a.value,query:""}:{...s,query:a.value};
 return {...next,selected:active(next)?.id??visible(next)[0]?.id??null};
}

export const collapseKeys=["section:fav","section:global","section:libraries","section:smart","section:topics","all","projects"];
export type SideNode={key:string;label:string;parents:string[]};
export function sideVisible(s:State,key:string,nodes:SideNode[]):boolean{
 const n=nodes.find(n=>n.key===key);if(!n)return false;
 const q=s.sideQuery.trim().toLowerCase();
 if(!q)return !n.parents.some(k=>s.collapsed.includes(k));
 const matches=(x:SideNode)=>x.label.toLowerCase().includes(q);
 return matches(n)||nodes.some(x=>matches(x)&&x.parents.includes(key))||nodes.some(x=>matches(x)&&n.parents.includes(x.key));
}
export function sideCount(s:State,key:string){return Object.hasOwn(groups,key)?visible({...s,group:key,query:""}).length:null}

export function workspaceSnapshot(s:State){return {schema:1,window:s.window,metadata:s.metadata,appearance:s.appearance}}
export function decodeWorkspace(raw:unknown):{window:WindowPrefs;metadata:Record<string,Metadata>;appearance:Appearance}{
 const v=raw as {schema:number;window:WindowPrefs;metadata:Record<string,Metadata>;appearance?:Appearance};
 if(!v||(v.appearance!==undefined&&!validAppearance(v.appearance))||v.schema!==1||!v.window||!["list","stack","columns"].includes(v.window.layout)||!["side","ins","focus"].every(k=>typeof v.window[k as "side"|"ins"|"focus"]==="boolean")||!v.metadata||typeof v.metadata!=="object"||Array.isArray(v.metadata))throw Error("invalid workspace");
 const sizes={...splitDefaults};
 if(v.window.sizes!==undefined){
  if(!v.window.sizes||typeof v.window.sizes!=="object")throw Error("invalid sizes");
  for(const key of Object.keys(splitDefaults) as SplitKey[]){
   const n=v.window.sizes[key];if(typeof n!=="number"||!Number.isFinite(n)||n<splitLimits[key][0]||n>splitLimits[key][1])throw Error("invalid sizes");
   sizes[key]=n;
  }
 }
 let scratch:State={...initial,group:"all",query:""};
 for(const [id,patch] of Object.entries(v.metadata)){
  if(!documents.some(d=>d.id===id)||!patch||typeof patch.name!=="string"||!Array.isArray(patch.tags)||typeof patch.comment!=="string"||typeof patch.favorite!=="boolean"||typeof patch.rating!=="number")throw Error("invalid metadata");
  scratch=reduce({...scratch,selected:id},{type:"metadata",id,patch});
  if(!Object.hasOwn(scratch.metadata,id))throw Error("invalid metadata");
 }
 return {window:{layout:v.window.layout,side:v.window.side,ins:v.window.ins,focus:v.window.focus,sizes},metadata:scratch.metadata,appearance:v.appearance??"light"};
}
export const workspaceKey="eva.product.workspace.v1";
export function saveWorkspace(storage:Pick<Storage,"setItem">,s:State){const value=workspaceSnapshot(s);decodeWorkspace(value);storage.setItem(workspaceKey,JSON.stringify(value))}
export function loadWorkspace(storage:Pick<Storage,"getItem">){const raw=storage.getItem(workspaceKey);if(raw===null||raw.length>100000)throw Error("invalid snapshot");const v=JSON.parse(raw);decodeWorkspace(v);return v}
