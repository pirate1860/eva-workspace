import {requestJSON,ApiError} from "./api-transport";
import documents from "./documents.json";
import type {Metadata} from "./state";
export type MetadataReceipt={id:string;revision:number;metadata:Metadata};
export class MetadataConflict extends Error {}
export function cleanMetadata(raw:unknown):Metadata{
 const v=raw as Metadata;
 const validText=(s:unknown,max:number,trim:boolean):s is string=>typeof s==="string"&&s.length<=max&&(!trim||s.length>0&&s.trim()===s)&&!/[\uD800-\uDFFF]/u.test(s);
 if(!v||typeof v!=="object"||Object.keys(v).sort().join(",")!=="comment,favorite,name,rating,tags"||!validText(v.name,160,true)||!Array.isArray(v.tags)||v.tags.length>20||!v.tags.every(t=>validText(t,40,true))||new Set(v.tags).size!==v.tags.length||!Number.isInteger(v.rating)||v.rating<0||v.rating>5||typeof v.favorite!=="boolean"||!validText(v.comment,1000,false))throw Error("invalid metadata");
 return {name:v.name,tags:[...v.tags],rating:v.rating,favorite:v.favorite,comment:v.comment};
}
export function decodeReceipt(raw:unknown,id:string):MetadataReceipt{
 const v=raw as MetadataReceipt;
 if(!v||v.id!==id||!documents.some(d=>d.id===id)||!Number.isSafeInteger(v.revision)||v.revision<0)throw Error("invalid receipt");
 return {id,revision:v.revision,metadata:cleanMetadata(v.metadata)};
}
export function sameMetadata(a:Metadata,b:Metadata){return JSON.stringify(cleanMetadata(a))===JSON.stringify(cleanMetadata(b))}
export async function requestMetadata(id:string,save?:{metadata:Metadata;expectedRevision:number}){
 if(!documents.some(d=>d.id===id))throw Error("unknown document");
 const body=save?{metadata:cleanMetadata(save.metadata),expectedRevision:save.expectedRevision}:undefined;
 if(body&&(!Number.isSafeInteger(body.expectedRevision)||body.expectedRevision<0||body.expectedRevision>=Number.MAX_SAFE_INTEGER))throw Error("invalid revision");
 let raw:unknown;
 try{raw=await requestJSON("/api/library/metadata/"+id,{body,header:body?"metadata":undefined,limit:65536})}
 catch(e){if(e instanceof ApiError&&e.status===409)throw new MetadataConflict("stale revision");throw e}
 const result=decodeReceipt(raw,id);
 if(body&&(result.revision!==body.expectedRevision+1||!sameMetadata(result.metadata,body.metadata)))throw Error("unexpected receipt");
 return result;
}
