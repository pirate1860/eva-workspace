const assert=require("node:assert/strict"), S=require("./sidebar-model.js");
const d={group:"projects",tags:["研究","知识架构"]};
const checks=[
["exact tag",()=>assert.equal(S.matchesExtra(d,"tag:研究"),true)],
["not substring",()=>assert.equal(S.matchesExtra(d,"tag:研"),false)],
["trash exclusion",()=>assert.equal(S.matchesExtra({...d,trashed:true},"tag:研究"),false)],
["architecture subgroup",()=>assert.equal(S.matchesExtra(d,"projects:architecture"),true)],
["other parent",()=>assert.equal(S.matchesExtra({...d,group:"references"},"projects:architecture"),false)],
["legacy fallback",()=>assert.equal(S.matchesExtra(d,"all"),null)],
["tag counts",()=>assert.equal(S.exactTags([d,d]).find(x=>x.name==="研究").count,2)],
["unique per document",()=>assert.equal(S.exactTags([{tags:["研究","研究"]}])[0].count,1)],
["trash excluded from tags",()=>assert.equal(S.exactTags([{...d,trashed:true}]).length,0)],
["nested search retains ancestors",()=>assert.equal(S.filterNodes(S.sections[2].nodes,"知识架构")[0].children[0].children[0].id,"projects:architecture")],
["no result",()=>assert.equal(S.filterNodes(S.sections[2].nodes,"xyz").length,0)],
["blank filter",()=>assert.deepEqual(S.filterNodes(S.sections[2].nodes," "),S.sections[2].nodes)],
["default mode",()=>assert.deepEqual(S.normalize(null),{mode:"library",collapsed:[]})],
["collapse dedupe",()=>assert.deepEqual(S.normalize({mode:"tags",collapsed:["a","a",2]}),{mode:"tags",collapsed:["a"]})]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
