const assert=require("node:assert/strict"),N=require("./navigation-model.js"),G=require("./grid-model.js");
const checks=[
["root path",()=>assert.deepEqual(N.path("all").map(x=>x.id),["all"])],
["project path",()=>assert.deepEqual(N.path("projects").map(x=>x.id),["all","projects"])],
["nested path",()=>assert.deepEqual(N.path("projects:architecture").map(x=>x.id),["all","projects","projects:architecture"])],
["tag path",()=>assert.deepEqual(N.path("tag:研究").map(x=>x.id),["tags","tag:研究"])],
["smart path",()=>assert.equal(N.path("pdf")[0].icon,"pdf")],
["new visit",()=>assert.deepEqual(N.visit(["all"],0,"projects"),{history:["all","projects"],index:1})],
["same visit",()=>assert.deepEqual(N.visit(["all"],0,"all"),{history:["all"],index:0})],
["discard forward branch",()=>assert.deepEqual(N.visit(["all","projects","pdf"],1,"trash"),{history:["all","projects","trash"],index:2})],
["history bounded",()=>assert.equal(N.visit(Array.from({length:50},(_,i)=>String(i)),49,"new").history.length,50)],
["step left bound",()=>assert.equal(N.step(["a","b"],0,-1),0)],
["step right bound",()=>assert.equal(N.step(["a","b"],1,1),1)],
["selection totals",()=>assert.deepEqual(N.statistics([{id:"a",size:"2 KB"},{id:"b",size:"—"}],["a","b","a","missing"],7,G.sizeBytes),{visible:2,total:7,selected:2,bytes:2048,unknown:1})],
["empty selection",()=>assert.deepEqual(N.statistics([],["a"],7,G.sizeBytes),{visible:0,total:7,selected:0,bytes:0,unknown:0})],
["size display",()=>assert.equal(N.sizeLabel(2.4*1048576),"2.4 MB")],
["KB display",()=>assert.equal(N.sizeLabel(1024),"1.0 KB")]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
