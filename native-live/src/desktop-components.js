(function(root){
"use strict";
function fileKind(kind){return kind==="PDF"?"pdf":kind==="Markdown"?"md":"text"}
function menuIndex(index,key,count){if(count<=0)return -1;if(key==="Home")return 0;if(key==="End")return count-1;if(key==="ArrowDown")return (index+1+count)%count;if(key==="ArrowUp")return (index-1+count)%count;return index}
function menuPosition(x,y,w,h,vw,vh){return {left:Math.max(4,Math.min(x,vw-w-4)),top:Math.max(4,Math.min(y,vh-h-4))}}
function normalizeTag(value,tags){const t=String(value).trim();return t&&t.length<=80&&!tags.includes(t)?t:null}
function fileIcon(kind){const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 20 22");svg.setAttribute("class","file-glyph");svg.setAttribute("aria-hidden","true");const k=fileKind(kind);svg.dataset.kind=k;const marks={pdf:'<rect x="3" y="10" width="14" height="7" rx="1.5" fill="#b95c55"/><text x="10" y="15.2" fill="white" font-size="5.4" text-anchor="middle" font-family="sans-serif" font-weight="700">PDF</text>',md:'<path d="M5.5 15v-4l2.5 2.5 2.5-2.5v4m2-2 2.5 2.5 2.5-2.5m-2.5-3v5" stroke="#52799b" stroke-width="1.1" fill="none"/>',text:'<path d="M6 11h8m-8 3h8m-8 3h6" stroke="#8192a4" stroke-width="1.1"/>'};svg.innerHTML='<path d="M4 1.5h8l4 4V20H4z" fill="#fafbfd" stroke="#9da9b6" stroke-width=".8"/><path d="M12 1.5v4h4" fill="#e4eaf0" stroke="#9da9b6" stroke-width=".8"/>'+marks[k];return svg}
function tagToken(text,onRemove){const b=document.createElement("span"),label=document.createElement("span"),x=document.createElement("button");b.className="tag";label.textContent=text;x.textContent="×";x.type="button";x.setAttribute("aria-label","移除 "+text);x.onclick=onRemove;b.append(label,x);return b}
const api={fileKind,menuIndex,menuPosition,normalizeTag,fileIcon,tagToken};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVAComponents=api;
})(typeof globalThis!=="undefined"?globalThis:this);
