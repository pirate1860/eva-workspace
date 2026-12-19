const assert=require("node:assert/strict"),G=require("./grid-model.js");
const ids=["a","b","c","d"],d=G.normalize(null);
const checks=[
["default visible columns",()=>assert.deepEqual(d.hidden,["tags"])],
["protect name",()=>assert.deepEqual(G.normalize({hidden:["name","date"]}).hidden,["date"])],
["invalid width",()=>assert.equal(G.normalize({widths:{name:"20"}}).widths.name,360)],
["min width",()=>assert.equal(G.normalize({widths:{name:20}}).widths.name,140)],
["max width",()=>assert.equal(G.normalize({widths:{name:999}}).widths.name,700)],
["single selection",()=>assert.deepEqual(G.select(ids,["a"],"c","a","single"),{ids:["c"],anchor:"c"})],
["toggle add",()=>assert.deepEqual(G.select(ids,["a"],"c","a","toggle").ids,["a","c"])],
["toggle remove",()=>assert.deepEqual(G.select(ids,["a","c"],"a","c","toggle").ids,["c"])],
["range forward",()=>assert.deepEqual(G.select(ids,["a"],"c","a","range").ids,["a","b","c"])],
["range reverse",()=>assert.deepEqual(G.select(ids,["d"],"b","d","range").ids,["b","c","d"])],
["range anchor preserved",()=>assert.equal(G.select(ids,["d"],"b","d","range").anchor,"d")],
["unknown record",()=>assert.deepEqual(G.select(ids,["a","z"],"x","a","single").ids,["a"])],
["numeric size",()=>assert.equal(G.sizeBytes("2.4 MB"),2.4*1048576)],
["unknown size",()=>assert.equal(G.sizeBytes("—"),-1)],
["sort size",()=>assert.ok(G.compare({size:"2 MB"},{size:"900 KB"},"size")>0)],
["sort tags",()=>assert.equal(G.compare({tags:["a"]},{tags:["a"]},"tags"),0)],
["preference round trip",()=>assert.deepEqual(G.normalize(JSON.parse(JSON.stringify(d))),d)]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
