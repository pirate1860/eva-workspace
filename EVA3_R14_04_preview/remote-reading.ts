import {requestJSON,ApiError} from "./api-transport";
import manifest from "./fixture-manifest.json";
import {sourceHash,pages,type PdfState} from "./pdf-state";
export type Reading=Pick<PdfState,"page"|"zoom"|"mode"|"thumbs">;
export type ReadingReceipt={revision:number;reading:Reading};
export class ReadingConflict extends Error {}
export const pdfBase="/api/library/pdf/d02/";
export function readingOf(pdf:PdfState):Reading{const {page,zoom,mode,thumbs}=pdf;return {page,zoom,mode,thumbs}}
export function cleanReading(raw:unknown):Reading{
 const v=raw as Reading;
 if(!v||Object.keys(v).sort().join(",")!=="mode,page,thumbs,zoom"||!Number.isInteger(v.page)||v.page<1||v.page>pages.length||!Number.isFinite(v.zoom)||v.zoom<25||v.zoom>200||!["width","page","manual"].includes(v.mode)||typeof v.thumbs!=="boolean")throw Error("invalid reading");
 return readingOf(v as PdfState);
}
export function decodeReading(raw:unknown):ReadingReceipt{
 const v=raw as {manifest:typeof manifest;revision:number;reading:unknown};
 if(!v||!v.manifest||v.manifest.document_id!=="d02"||v.manifest.source_sha256!==sourceHash||!v.manifest.assets||Object.keys(v.manifest.assets).length!==Object.keys(manifest.assets).length||!Object.entries(manifest.assets).every(([k,h])=>v.manifest.assets[k as keyof typeof manifest.assets]===h)||!Number.isSafeInteger(v.revision)||v.revision<0)throw Error("invalid resource identity");
 return {revision:v.revision,reading:cleanReading(v.reading)};
}
export async function requestReading(save?:{reading:Reading;expectedRevision:number}){
 const body=save?{documentSha256:sourceHash,reading:cleanReading(save.reading),expectedRevision:save.expectedRevision}:undefined;
 if(body&&(!Number.isSafeInteger(body.expectedRevision)||body.expectedRevision<0||body.expectedRevision>=Number.MAX_SAFE_INTEGER))throw Error("invalid revision");
 let raw:unknown;
 try{raw=await requestJSON(pdfBase+"reading",{body,header:body?"reading":undefined,limit:65536})}
 catch(e){if(e instanceof ApiError&&e.status===409)throw new ReadingConflict("stale revision");throw e}
 const result=decodeReading(raw);
 if(body&&(result.revision!==body.expectedRevision+1||JSON.stringify(result.reading)!==JSON.stringify(body.reading)))throw Error("unexpected reading receipt");
 return raw;
}
