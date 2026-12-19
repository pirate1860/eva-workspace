(function(root){"use strict";
const names={all:"研究资料库",projects:"研究项目",references:"参考资料","projects:architecture":"知识架构","projects:evidence":"研究证据",inbox:"全局收件箱",favorites:"收藏文档",tags:"全部标签",trash:"废纸篓",recent:"最近修改",pdf:"PDF 文档","topic:architecture":"知识架构","topic:evidence":"证据管理"};
function path(g){const node=(id)=>({id,label:names[id],icon:id==="all"?"database":"folder"});if(g==="all")return [node(g)];if(g==="projects"||g==="references")return [node("all"),node(g)];if(g==="projects:architecture"||g==="projects:evidence")return [node("all"),node("projects"),node(g)];if(g.startsWith("tag:"))return [{id:"tags",label:names.tags,icon:"tag"},{id:g,label:g.slice(4),icon:"tag"}];return [{id:g,label:names[g]||g,icon:({inbox:"inbox",favorites:"star",trash:"trash",recent:"clock",pdf:"pdf",tags:"tag"})[g]||"tag"}]}
function visit(history,index,g){if(history[index]===g)return {history:[...history],index};const next=[...history.slice(0,index+1),g].slice(-50);return {history:next,index:next.length-1}}
function step(history,index,delta){return Math.max(0,Math.min(history.length-1,index+delta))}
function statistics(items,chosen,allCount,sizeBytes){const ids=new Set(chosen),selected=items.filter(d=>ids.has(d.id));let bytes=0,unknown=0;for(const d of selected){const n=sizeBytes(d.size);if(Number.isFinite(n)&&n>=0)bytes+=n;else unknown++}return {visible:items.length,total:allCount,selected:selected.length,bytes,unknown}}
function sizeLabel(n){if(n>=1048576)return (n/1048576).toFixed(1)+" MB";if(n>=1024)return (n/1024).toFixed(1)+" KB";return Math.round(n)+" B"}
const api={path,visit,step,statistics,sizeLabel};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVANavigation=api;
})(typeof globalThis!=="undefined"?globalThis:this);
