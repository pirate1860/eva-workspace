const assert=require("node:assert/strict");
function matchesGroup(d,g){return !!(g==="trash"?d.trashed:!d.trashed&&(g==="all"||g==="recent"||g==="favorites"&&d.favorite||g==="pdf"&&d.kind==="PDF"||g==="tags"&&d.tags.length||g==="topic:architecture"&&d.tags.includes("知识架构")||g==="topic:evidence"&&d.tags.includes("证据")||d.group===g))}
const d={group:"projects",kind:"PDF",tags:["知识架构"],favorite:true};
const cases=[["projects",true],["all",true],["recent",true],["pdf",true],["favorites",true],["tags",true],["topic:architecture",true],["topic:evidence",false],["trash",false],["inbox",false]];
for(const [g,v] of cases){assert.equal(matchesGroup(d,g),v);console.log("PASS "+g)}
assert.equal(matchesGroup({...d,trashed:true},"all"),false);console.log("PASS trash exclusion");
assert.equal(matchesGroup({...d,trashed:true},"trash"),true);console.log("PASS trash inclusion");
