import {excerpt,snapshot,type Snapshot} from "./research-state";
import {pages,sourceHash,type PdfState} from "./pdf-state";
export const key="eva.product.research.v1."+sourceHash;
export function decode(raw:string):Snapshot{
 if(raw.length>1048576)throw Error("快照过大");
 const s=JSON.parse(raw);
 if(s?.schema!==1||s.documentSha256!==sourceHash||!Array.isArray(s.excerpts)||s.excerpts.length>1000)throw Error("快照身份或格式错误");
 const seen=new Set<string>();
 const excerpts=s.excerpts.map((e:any)=>{
  if(e?.schema!==1||e.documentSha256!==sourceHash||!Number.isInteger(e.page)||!Number.isInteger(e.line)||!Array.isArray(e.wordIndexes)||e.wordIndexes.length!==1||!Number.isInteger(e.wordIndexes[0]))throw Error("摘录格式错误");
  const c=excerpt(e.page,e.line,e.wordIndexes[0]);
  if(c.id!==e.id||seen.has(c.id))throw Error("摘录身份错误");
  seen.add(c.id);return c;
 });
 const r=s.reading;
 if(!r||!Number.isInteger(r.page)||r.page<1||r.page>pages.length||!Number.isFinite(r.zoom)||r.zoom<25||r.zoom>200||!["width","page","manual"].includes(r.mode)||typeof r.thumbs!=="boolean")throw Error("阅读状态错误");
 return {schema:1,documentSha256:sourceHash,excerpts,reading:{page:r.page,zoom:r.zoom,mode:r.mode,thumbs:r.thumbs}};
}
export function saveLocal(storage:Pick<Storage,"setItem">,excerpts:Snapshot["excerpts"],pdf:PdfState){
 const raw=JSON.stringify(snapshot(excerpts,pdf));decode(raw);storage.setItem(key,raw);
}
export function loadLocal(storage:Pick<Storage,"getItem">){
 const raw=storage.getItem(key);if(raw===null)throw Error("尚无本地快照");return decode(raw);
}
