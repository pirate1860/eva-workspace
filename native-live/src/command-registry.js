(function(root){"use strict";
const optional=["newDoc","importDoc","favorite","tagFocus"],modes=["both","icons","text"];
function preferences(raw){const r=raw&&typeof raw==="object"?raw:{};return {mode:modes.includes(r.mode)?r.mode:"both",hidden:optional.filter(id=>Array.isArray(r.hidden)&&r.hidden.includes(id))}}
function shortcut(e){if(e.isComposing||e.repeat||e.altKey||!(e.ctrlKey||e.metaKey))return null;const k=String(e.key).toLowerCase();return !e.shiftKey&&k==="f"?"search":!e.shiftKey&&k==="b"?"toggleSide":e.shiftKey&&k==="f"?"favorite":null}
class Registry{constructor(){this.entries=new Map()}add(id,entry){if(this.entries.has(id))throw Error("Duplicate command: "+id);this.entries.set(id,entry)}enabled(id){const e=this.entries.get(id);return !!e&&(!e.enabled||e.enabled())}run(id){if(!this.enabled(id))return false;this.entries.get(id).run();return true}}
const api={Registry,preferences,shortcut,optional};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EVACommands=api;
})(typeof globalThis!=="undefined"?globalThis:this);
