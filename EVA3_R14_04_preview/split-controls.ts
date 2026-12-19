import {splitDefaults,splitLimits,type SplitKey,type State,type Action} from "./state";
import type React from "react";
export function splitProps(state:State,dispatch:(a:Action)=>void,key:SplitKey){
 const horizontal=key==="stack", reverse=key==="ins";
 const send=(value:number)=>dispatch({type:"resize",key,value});
 const position=(e:React.PointerEvent<HTMLElement>)=>{
  const rect=e.currentTarget.parentElement?.getBoundingClientRect();if(!rect)return;
  const span=horizontal?rect.height:rect.width;if(span<=0)return;
  const offset=horizontal?e.clientY-rect.top:reverse?rect.right-e.clientX:e.clientX-rect.left;
  send(100*offset/span);
 };
 return {role:"separator",tabIndex:0,"aria-orientation":horizontal?"horizontal":"vertical","aria-valuemin":splitLimits[key][0],"aria-valuemax":splitLimits[key][1],"aria-valuenow":state.window.sizes[key],
 onPointerDown:(e:React.PointerEvent<HTMLElement>)=>{if(e.button!==0||!e.isPrimary)return;e.preventDefault();e.currentTarget.focus();e.currentTarget.setPointerCapture(e.pointerId);},
 onPointerMove:(e:React.PointerEvent<HTMLElement>)=>{if(e.currentTarget.hasPointerCapture(e.pointerId))position(e)},
 onPointerUp:(e:React.PointerEvent<HTMLElement>)=>{if(e.currentTarget.hasPointerCapture(e.pointerId)){position(e);e.currentTarget.releasePointerCapture(e.pointerId)}},
 onPointerCancel:(e:React.PointerEvent<HTMLElement>)=>{if(e.currentTarget.hasPointerCapture(e.pointerId))e.currentTarget.releasePointerCapture(e.pointerId)},
 onDoubleClick:()=>send(splitDefaults[key]),
 onKeyDown:(e:React.KeyboardEvent<HTMLElement>)=>{
  const delta=horizontal?(e.key==="ArrowDown"?1:e.key==="ArrowUp"?-1:0):(e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0)*(reverse?-1:1);
  if(e.key==="Home"||e.key==="End"||delta){e.preventDefault();send(e.key==="Home"?splitLimits[key][0]:e.key==="End"?splitLimits[key][1]:state.window.sizes[key]+delta*(e.shiftKey?5:1))}
 }};
}
