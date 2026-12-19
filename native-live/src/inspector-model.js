(function(root){"use strict";
function normalize(raw){const r=raw&&typeof raw==="object"?raw:{};const text=(v,n)=>typeof v==="string"?v.trim().slice(0,n):"";return {alias:text(r.alias,120),url:text(r.url,500),comment:text(r.comment,1000),rating:Number.isInteger(r.rating)?Math.max(0,Math.min(5,r.rating)):0,state:["未审核","审核中","已审核"].includes(r.state)?r.state:"未审核",priority:["普通","重要","紧急"].includes(r.priority)?r.priority:"普通"}}
function update(raw,key,value){const m=normalize(raw);if(!Object.hasOwn(m,key))return m;return normalize({...m,[key]:value})}
function related(doc,docs){return docs.filter(d=>d.id!==doc.id&&!d.trashed).map(d=>({id:d.id,name:d.name,shared:[...new Set(d.tags.filter(t=>doc.tags.includes(t)))]})).filter(d=>d.shared.length).sort((a,b)=>b.shared.length-a.shared.length||a.name.localeCompare(b.name,"zh-CN"))}
const api={normalize,update,related};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVAInspector=api;
})(typeof globalThis!=="undefined"?globalThis:this);
