(function(root){"use strict";
const sections=[
{id:"fav",name:"收藏夹",nodes:[{id:"favorites",name:"收藏文档",icon:"star"}]},
{id:"global",name:"全局",nodes:[{id:"inbox",name:"全局收件箱",icon:"inbox"},{id:"tags",name:"全部标签",icon:"tag"},{id:"trash",name:"废纸篓",icon:"trash"}]},
{id:"libraries",name:"打开的资料库",nodes:[{id:"all",name:"研究资料库",icon:"database",children:[{id:"projects",name:"研究项目",icon:"folder",children:[{id:"projects:architecture",name:"知识架构",icon:"folder"},{id:"projects:evidence",name:"研究证据",icon:"folder"}]},{id:"references",name:"参考资料",icon:"folder"}]}]},
{id:"smart",name:"智能分组",nodes:[{id:"recent",name:"最近修改",icon:"clock"},{id:"pdf",name:"PDF 文档",icon:"pdf"}]},
{id:"topics",name:"研究专题 · 示例",nodes:[{id:"topic:architecture",name:"知识架构",icon:"tag"},{id:"topic:evidence",name:"证据管理",icon:"tag"}]}];
function exactTags(docs){const m=new Map();for(const d of docs){if(d.trashed)continue;for(const t of new Set(d.tags||[]))m.set(t,(m.get(t)||0)+1)}return [...m].sort((a,b)=>a[0].localeCompare(b[0],"zh-CN")).map(([name,count])=>({id:"tag:"+name,name,count,icon:"tag"}))}
function matchesExtra(d,g){if(g.startsWith("tag:"))return !d.trashed&&d.tags.includes(g.slice(4));if(g==="projects:architecture")return !d.trashed&&d.group==="projects"&&d.tags.includes("知识架构");if(g==="projects:evidence")return !d.trashed&&d.group==="projects"&&d.tags.includes("证据");return null}
function filterNodes(nodes,q){const needle=q.trim().toLowerCase();if(!needle)return nodes;return nodes.flatMap(n=>{if(n.name.toLowerCase().includes(needle))return [n];const children=filterNodes(n.children||[],needle);return children.length?[{...n,children}]:[]})}
function normalize(raw){const a=raw&&typeof raw==="object"?raw:{};return {mode:a.mode==="tags"?"tags":"library",collapsed:Array.isArray(a.collapsed)?[...new Set(a.collapsed.filter(x=>typeof x==="string"&&x.length<=100))].slice(0,100):[]}}
const api={sections,exactTags,matchesExtra,filterNodes,normalize};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVASidebar=api;
})(typeof globalThis!=="undefined"?globalThis:this);
