import {requestJSON,ApiError} from "./api-transport";
import {decode} from "./local-repository";
import {sourceHash} from "./pdf-state";
import type {Snapshot,Excerpt} from "./research-state";
export type ResearchReceipt={revision:number;snapshot:Snapshot|null};
export class ResearchConflict extends Error{}
export function decodeResearch(raw:unknown):ResearchReceipt{
 const v=raw as ResearchReceipt;
 if(!v||!Number.isSafeInteger(v.revision)||v.revision<0||(v.revision===0)!==(v.snapshot===null))throw Error("invalid research revision");
 return {revision:v.revision,snapshot:v.snapshot===null?null:decode(JSON.stringify(v.snapshot))};
}
export function researchDiff(local:Excerpt[],remote:Excerpt[]){
 const a=new Set(local.map(e=>e.id)),b=new Set(remote.map(e=>e.id));
 return {localOnly:local.filter(e=>!b.has(e.id)),remoteOnly:remote.filter(e=>!a.has(e.id)),shared:local.filter(e=>b.has(e.id)).length};
}
// Explicit union, not a three-way merge: previously deleted excerpts may reappear.
export function mergeResearch(local:Excerpt[],remote:Excerpt[],pdf:import("./pdf-state").PdfState):Snapshot{
 const reading={page:pdf.page,zoom:pdf.zoom,mode:pdf.mode,thumbs:pdf.thumbs};
 const canonical=(excerpts:Excerpt[])=>decode(JSON.stringify({schema:1,documentSha256:sourceHash,excerpts,reading}));
 const a=canonical(local),b=canonical(remote);
 const byId=new Map(a.excerpts.map(e=>[e.id,e]));
 for(const e of b.excerpts)if(!byId.has(e.id))byId.set(e.id,e);
 return canonical([...byId.values()]);
}
export async function requestResearch(save?:{snapshot:Snapshot;expectedRevision:number}){
 const body=save?{snapshot:decode(JSON.stringify(save.snapshot)),expectedRevision:save.expectedRevision}:undefined;
 if(body&&(!Number.isSafeInteger(body.expectedRevision)||body.expectedRevision<0||body.expectedRevision>=Number.MAX_SAFE_INTEGER||!Number.isInteger(body.snapshot.reading?.zoom)))throw Error("invalid research save");
 let raw:unknown;
 try{raw=await requestJSON("/api/research/snapshot",{body,header:body?"snapshot":undefined,limit:1048576})}
 catch(e){if(e instanceof ApiError&&e.status===409)throw new ResearchConflict("stale revision");throw e}
 const result=decodeResearch(raw);
 if(body&&(result.revision!==body.expectedRevision+1||JSON.stringify(result.snapshot)!==JSON.stringify(body.snapshot)))throw Error("unexpected research receipt");
 return raw;
}
