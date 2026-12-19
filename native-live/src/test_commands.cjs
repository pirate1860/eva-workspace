const assert=require("node:assert/strict"),C=require("./command-registry.js");
const r=new C.Registry();let count=0,enabled=true;r.add("x",{run:()=>count++,enabled:()=>enabled});
const checks=[
["default preferences",()=>assert.deepEqual(C.preferences(null),{mode:"both",hidden:[]})],
["valid icon mode",()=>assert.equal(C.preferences({mode:"icons"}).mode,"icons")],
["valid text mode",()=>assert.equal(C.preferences({mode:"text"}).mode,"text")],
["invalid mode",()=>assert.equal(C.preferences({mode:"unknown"}).mode,"both")],
["protect essential controls",()=>assert.deepEqual(C.preferences({hidden:["newDoc","toggleIns","newDoc"]}).hidden,["newDoc"])],
["unknown command",()=>assert.equal(r.run("missing"),false)],
["execute command",()=>{assert.equal(r.run("x"),true);assert.equal(count,1)}],
["disabled command",()=>{enabled=false;assert.equal(r.run("x"),false);assert.equal(count,1)}],
["duplicate declaration",()=>assert.throws(()=>r.add("x",{run(){}}))],
["search shortcut",()=>assert.equal(C.shortcut({ctrlKey:true,key:"f"}),"search")],
["mac sidebar shortcut",()=>assert.equal(C.shortcut({metaKey:true,key:"B"}),"toggleSide")],
["favorite shortcut",()=>assert.equal(C.shortcut({ctrlKey:true,shiftKey:true,key:"F"}),"favorite")],
["ignore typing",()=>assert.equal(C.shortcut({key:"f"}),null)],
["ignore composing",()=>assert.equal(C.shortcut({ctrlKey:true,key:"f",isComposing:true}),null)],
["ignore repeat",()=>assert.equal(C.shortcut({ctrlKey:true,key:"f",repeat:true}),null)],
["ignore alt combinations",()=>assert.equal(C.shortcut({ctrlKey:true,altKey:true,key:"f"}),null)]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
