const assert=require("node:assert/strict"), c=require("./desktop-components.js");
const checks=[
["PDF icon",()=>assert.equal(c.fileKind("PDF"),"pdf")],
["Markdown icon",()=>assert.equal(c.fileKind("Markdown"),"md")],
["Text fallback",()=>assert.equal(c.fileKind("unknown"),"text")],
["down wrap",()=>assert.equal(c.menuIndex(2,"ArrowDown",3),0)],
["up wrap",()=>assert.equal(c.menuIndex(0,"ArrowUp",3),2)],
["home",()=>assert.equal(c.menuIndex(2,"Home",3),0)],
["end",()=>assert.equal(c.menuIndex(0,"End",3),2)],
["empty menu",()=>assert.equal(c.menuIndex(0,"Home",0),-1)],
["viewport right/bottom",()=>assert.deepEqual(c.menuPosition(900,700,190,100,1000,760),{left:806,top:656})],
["viewport left/top",()=>assert.deepEqual(c.menuPosition(-2,-1,190,100,1000,760),{left:4,top:4})],
["trim tag",()=>assert.equal(c.normalizeTag("  研究 ",[]),"研究")],
["duplicate tag",()=>assert.equal(c.normalizeTag("研究",["研究"]),null)],
["empty tag",()=>assert.equal(c.normalizeTag(" ",[]),null)],
["long tag",()=>assert.equal(c.normalizeTag("x".repeat(81),[]),null)]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
