export type Appearance="light"|"dark"|"system";
export function validAppearance(v:unknown):v is Appearance{return v==="light"||v==="dark"||v==="system"}
export function nextAppearance(v:Appearance):Appearance{return v==="light"?"dark":v==="dark"?"system":"light"}
export function appearanceLabel(v:Appearance){return v==="light"?"浅色":v==="dark"?"深色":"跟随系统"}
export function effectiveDark(v:Appearance,systemDark:boolean){return v==="dark"||(v==="system"&&systemDark)}
export function bindAppearance(v:Appearance,body:HTMLElement,media:MediaQueryList){
 const apply=()=>{const dark=effectiveDark(v,media.matches);body.classList.toggle("dark",dark);body.dataset.appearance=v;body.dataset.resolvedAppearance=dark?"dark":"light"};
 apply();
 if(v==="system")media.addEventListener("change",apply);
 return ()=>{if(v==="system")media.removeEventListener("change",apply)};
}
