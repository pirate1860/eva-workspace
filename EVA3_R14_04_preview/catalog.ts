import {requestJSON} from "./api-transport";
import documents from "./documents.json";
export type CatalogDoc=typeof documents[number];
export function decodeCatalog(raw:unknown):CatalogDoc[]{
 const v=raw as {schema:number;source:string;documents:CatalogDoc[]};
 if(!v||v.schema!==1||v.source!=="demo-catalog"||!Array.isArray(v.documents)||v.documents.length>documents.length)throw Error("invalid catalog");
 const seen=new Set<string>();
 return v.documents.map(x=>{
  const base=documents.find(d=>d.id===x?.id);
  if(!base||seen.has(x.id)||x.kind!==base.kind||x.group!==base.group||x.body!==base.body||x.size!==base.size||x.date!==base.date||typeof x.name!=="string"||!x.name.trim()||x.name.length>160||typeof x.favorite!=="boolean"||!Array.isArray(x.tags)||x.tags.length>20||x.tags.some(t=>typeof t!=="string"||t.length>40))throw Error("invalid catalog row");
  seen.add(x.id);
  return {...base,name:x.name,tags:[...x.tags],favorite:x.favorite};
 });
}
export async function loadCatalog(){
 return decodeCatalog(await requestJSON("/api/library/catalog",{limit:1048576}));
}
