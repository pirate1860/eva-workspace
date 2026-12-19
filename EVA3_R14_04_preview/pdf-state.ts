import geometry from "./geometry.json";
export const fixtureId="d02";
export const sourceHash=geometry.sha256;
export const pages=geometry.pages;
export type PdfState={page:number;zoom:number;mode:"width"|"page"|"manual";thumbs:boolean;query:string;hit:number};
export const pdfInitial:PdfState={page:1,zoom:100,mode:"width",thumbs:true,query:"",hit:0};
export function matches(q:string){
 const term=q.trim().toLowerCase();
 return term?pages.flatMap(p=>p.lines.flatMap((line,l)=>line.flatMap((word,w)=>word.text.toLowerCase().includes(term)?[{page:p.page,line:l,word:w,rect:word.rect}]:[]))):[];
}
export function pdfReduce(s:PdfState,action:string,value:string|number):PdfState{
 switch(action){
 case "pdfPage":return typeof value==="number"&&Number.isInteger(value)&&value>=1&&value<=pages.length?{...s,page:value}:s;
 case "pdfZoom":return typeof value==="number"&&Number.isFinite(value)?{...s,zoom:Math.min(200,Math.max(25,value)),mode:"manual"}:s;
 case "pdfFit":return value==="width"||value==="page"?{...s,mode:value}:s;
 case "pdfThumbs":return {...s,thumbs:!s.thumbs};
 case "pdfQuery":{const query=String(value).slice(0,160),hits=matches(query);return {...s,query,hit:0,page:hits[0]?.page??s.page}}
 case "pdfHit":{const hits=matches(s.query);if(!hits.length)return s;const hit=(s.hit+(value===-1?-1:1)+hits.length)%hits.length;return {...s,hit,page:hits[hit].page}}
 default:return s;
 }
}
