(function(root){"use strict";
const defaults={mode:"standard",side:216,ins:294,listWidth:330,listHeight:264,sideHidden:false,insHidden:false,dark:false};
const modes=["standard","vertical","list-only","read-only"];
function clamp(n,min,max){return Math.round(Math.max(min,Math.min(max,n)))}
function normalize(raw){const a=raw&&typeof raw==="object"?raw:{};const out={...defaults};if(modes.includes(a.mode))out.mode=a.mode;for(const [k,min,max] of [["side",145,340],["ins",210,440],["listWidth",130,500],["listHeight",110,620]])if(typeof a[k]==="number"&&Number.isFinite(a[k]))out[k]=clamp(a[k],min,max);for(const k of ["sideHidden","insHidden","dark"])if(typeof a[k]==="boolean")out[k]=a[k];return out}
function resolve(raw,width,height){const s=normalize(raw),w=Math.max(0,width),h=Math.max(0,height);let showSide=!s.sideHidden&&s.mode!=="read-only",showIns=!s.insHidden&&s.mode!=="read-only";
const minCenter=s.mode==="vertical"?520:420;
if(w<(showSide?150:0)+(showIns?215:0)+minCenter+(showSide?5:0)+(showIns?5:0))showIns=false;
if(w<(showSide?150:0)+minCenter+(showSide?5:0))showSide=false;
const gaps=5*(Number(showSide)+Number(showIns)),available=Math.max(0,w-gaps-minCenter);
let side=showSide?clamp(s.side,145,Math.max(145,available-(showIns?210:0))):0;
let ins=showIns?clamp(s.ins,210,Math.max(210,available-side)):0;
const center=Math.max(0,w-gaps-side-ins);
const listWidth=clamp(s.listWidth,Math.min(130,Math.max(0,center-5-270)),Math.max(0,center-5-270));
const listHeight=clamp(s.listHeight,Math.min(110,Math.max(0,h-115-190)),Math.max(0,h-115-190));
return {side,ins,center,listWidth,listHeight,showSide,showIns,autoSide:!showSide&&!s.sideHidden&&s.mode!=="read-only",autoIns:!showIns&&!s.insHidden&&s.mode!=="read-only"}}
function resize(raw,key,value){return normalize({...normalize(raw),[key]:value})}
const api={defaults,normalize,resolve,resize,modes};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVALayout=api;
})(typeof globalThis!=="undefined"?globalThis:this);
