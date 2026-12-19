const assert=require("node:assert/strict");
const M=require("./eva-model.js");
/* libraryNode：平铺分组 -> 树 */
const rows=[{id:"a",name:"收件箱",parent_id:null},{id:"b",name:"项目资料",parent_id:null},{id:"c",name:"子组",parent_id:"b"}];
const tree=M.libraryNode({id:"L1",name:"资料库"},rows);
assert.deepEqual([tree.id,tree.name,tree.children.length],["lib:L1","资料库",2]);
assert.equal(tree.children.find(n=>n.name==="项目资料").children[0].id,"grp:c");
assert.deepEqual(M.flatten([tree]).map(n=>n.id),["lib:L1","grp:a","grp:b","grp:c"]);
/* index + pathOf：面包屑从子组一路回到资料库 */
const idx={label:{},parent:{},icon:{},fixed:{favorites:"收藏文档",trash:"废纸篓",tags:"全部标签"},dead:["smart"]};
M.index([tree],idx);idx.parent["grp:c"]="grp:b";idx.label["smart"]="智能分组";idx.parent["smart:s1"]="smart";
let p=M.pathOf("grp:c",idx).map(c=>c.label);
assert.deepEqual(p,["资料库","项目资料","子组"]);
assert.equal(M.pathOf("smart:s1",idx)[0].dead,true,"分区标题不可点击");
assert.equal(M.pathOf("favorites",idx)[0].dead,false);
/* kindOf */
assert.equal(M.kindOf("报告.PDF"),"PDF");assert.equal(M.kindOf("笔记.md"),"Markdown");assert.equal(M.kindOf("README"),"Text");
assert.equal(M.kindOf("数据.xlsx"),"XLSX");assert.equal(M.isTextLike("a.yaml"),true);
/* formatSize / parseContentRange */
assert.equal(M.formatSize(0),"0 B");assert.equal(M.formatSize(1536),"1.5 KB");assert.equal(M.formatSize(5*1048576),"5.0 MB");assert.equal(M.formatSize(-1),null);
assert.equal(M.parseContentRange("bytes 0-0/2048"),2048);assert.equal(M.parseContentRange("bytes */2048"),2048);assert.equal(M.parseContentRange("bytes 0-0/*"),null);
/* matchesNode */
const doc={id:"d1",trashed:false,favorite:true,kind:"PDF",tags:["研究"],libraryId:"L1",groups:[{id:"b",name:"项目资料"}]};
assert.equal(M.matchesNode(doc,"favorites",null),true);
assert.equal(M.matchesNode(doc,"grp:b",null),true);
assert.equal(M.matchesNode(doc,"grp:zz",null),false);
assert.equal(M.matchesNode(doc,"lib:L1",null),true);
assert.equal(M.matchesNode(doc,"tag:研究",null),true);
assert.equal(M.matchesNode(doc,"pdf",null),true);
assert.equal(M.matchesNode({...doc,trashed:true},"trash",null),true);
assert.equal(M.matchesNode(doc,"smart:s1",new Map([["smart:s1",new Set(["d1"])]])),true);
assert.equal(M.matchesNode(doc,"smart:s1",new Map([["smart:s1",new Set(["other"])]])),false);
console.log("test_model: PASS (24 assertions)");
