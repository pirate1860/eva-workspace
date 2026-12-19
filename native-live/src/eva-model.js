/* EVA 数据模型层：节点键、侧栏树、文件类型等纯函数，不碰界面，可用 node 测试。 */
(function(root,factory){const api=factory(root);if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVAModel=api;})(typeof globalThis!=="undefined"?globalThis:this,function(root){
"use strict";
const LIB="lib:",GRP="grp:",TAG="tag:",SMART="smart:",SEARCH="search:";
const TEXT_EXT=new Set(["md","markdown","txt","log","csv","tsv","json","html","htm","xml","yml","yaml"]);
function extOf(name){const s=String(name),i=s.lastIndexOf(".");return i<0?"":s.slice(i+1).toLowerCase()}
function kindOf(name){const e=extOf(name);if(e==="pdf")return "PDF";if(e==="md"||e==="markdown")return "Markdown";return !e||TEXT_EXT.has(e)?"Text":e.toUpperCase().slice(0,6)}
function isTextLike(name){return kindOf(name)==="Text"||kindOf(name)==="Markdown"}
function formatSize(n){if(!Number.isFinite(n)||n<0)return null;if(n>=1073741824)return (n/1073741824).toFixed(1)+" GB";if(n>=1048576)return (n/1048576).toFixed(1)+" MB";if(n>=1024)return (n/1024).toFixed(1)+" KB";return Math.round(n)+" B"}
function parseContentRange(header){const m=/\/(\d+|\*)\s*$/.exec(String(header||""));return m&&m[1]!=="*"?Number(m[1]):null}
/* 由分组平铺数据（id/name/parent_id）生成资料库树节点。 */
function libraryNode(lib,rows){const byParent=new Map();for(const r of rows||[]){const p=r.parent_id?GRP+r.parent_id:LIB+lib.id;if(!byParent.has(p))byParent.set(p,[]);byParent.get(p).push(r)}
  const build=key=>(byParent.get(key)||[]).map(r=>({id:GRP+r.id,name:r.name,icon:"folder",children:build(GRP+r.id)}));
  return {id:LIB+lib.id,name:lib.name,icon:"database",children:build(LIB+lib.id)}}
function flatten(nodes,depth,out){out=out||[];depth=depth||0;for(const n of nodes||[]){out.push({id:n.id,name:n.name,icon:n.icon,depth});flatten(n.children,depth+1,out)}return out}
/* 把树节点登记进索引：label/图标/父节点，供面包屑和菜单使用。 */
function index(nodes,idx){for(const n of nodes||[]){idx.label[n.id]=n.name;idx.icon[n.id]=n.icon;for(const c of n.children||[])idx.parent[c.id]=n.id;index(n.children,idx)}return idx}
function pathOf(key,idx){const crumbs=[];const seen=new Set();for(let k=key;k&&!seen.has(k);k=idx.parent[k]){seen.add(k);const navigable=k in idx.fixed||k.startsWith(TAG)||idx.label[k]!==undefined&&!idx.dead.includes(k);crumbs.unshift({id:k,label:idx.label[k]||(k.startsWith(TAG)?k.slice(TAG.length):k),icon:idx.icon[k]||"file",dead:!navigable})}return crumbs}
function matchesNode(d,g,members){if(g==="trash")return !!d.trashed;if(d.trashed)return false;
  if(g==="favorites")return !!d.favorite;if(g==="pdf")return d.kind==="PDF";if(g==="tags")return d.tags.length>0;
  if(g.startsWith(TAG))return d.tags.includes(g.slice(TAG.length));
  if(g.startsWith(LIB))return d.libraryId===g.slice(LIB.length);
  if(g.startsWith(GRP))return d.groups.some(x=>GRP+x.id===g);
  if(members&&members.has(g)){const set=members.get(g);return !!set&&set.has(d.id)}
  return false}
const api={LIB,GRP,TAG,SMART,SEARCH,extOf,kindOf,isTextLike,formatSize,parseContentRange,libraryNode,flatten,index,pathOf,matchesNode};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVAModel=api;
return api;
});
