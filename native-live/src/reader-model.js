(function(root){"use strict";
function kind(d){return !d?"empty":d.pdfUrl?"pdf":d.kind==="Markdown"?"markdown":d.kind==="PDF"?"sample":"text"}
function zoom(n){return Math.max(60,Math.min(180,Math.round(Number.isFinite(n)?n:100)))}
function blocks(body){return String(body).split(/\n\s*\n/).filter(x=>x.trim()).map((s,i)=>{const m=s.match(/^(#{1,3})\s+([^\n]+)$/);return m?{tag:"h"+m[1].length,text:m[2]}:{tag:i===0&&!s.includes("\n")?"h1":"p",text:s}})}
function pdfHeader(bytes){return bytes.length>=5&&[37,80,68,70,45].every((v,i)=>bytes[i]===v)}
const api={kind,zoom,blocks,pdfHeader};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVAReader=api;
})(typeof globalThis!=="undefined"?globalThis:this);
