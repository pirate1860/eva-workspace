const assert=require("node:assert/strict"),I=require("./inspector-model.js");
const checks=[
["defaults",()=>assert.deepEqual(I.normalize(null),{alias:"",url:"",comment:"",rating:0,state:"未审核",priority:"普通"})],
["alias trim",()=>assert.equal(I.normalize({alias:"  研究  "}).alias,"研究")],
["alias cap",()=>assert.equal(I.normalize({alias:"a".repeat(121)}).alias.length,120)],
["URL cap",()=>assert.equal(I.normalize({url:"a".repeat(501)}).url.length,500)],
["comment cap",()=>assert.equal(I.normalize({comment:"a".repeat(1001)}).comment.length,1000)],
["rating clamp",()=>assert.equal(I.normalize({rating:8}).rating,5)],
["negative rating",()=>assert.equal(I.normalize({rating:-1}).rating,0)],
["invalid rating",()=>assert.equal(I.normalize({rating:"5"}).rating,0)],
["state validation",()=>assert.equal(I.normalize({state:"invalid"}).state,"未审核")],
["priority validation",()=>assert.equal(I.normalize({priority:"紧急"}).priority,"紧急")],
["update immutable",()=>{const m=I.normalize(null);assert.equal(I.update(m,"rating",4).rating,4);assert.equal(m.rating,0)}],
["unknown property",()=>assert.deepEqual(I.update(null,"extra","x"),I.normalize(null))],
["related excludes self/trash",()=>assert.deepEqual(I.related({id:"a",tags:["x"]},[{id:"a",tags:["x"]},{id:"b",name:"B",tags:["x"]},{id:"c",tags:["x"],trashed:true}]).map(x=>x.id),["b"])],
["related ranks overlap",()=>assert.equal(I.related({id:"a",tags:["x","y"]},[{id:"b",name:"B",tags:["x"]},{id:"c",name:"C",tags:["x","y"]}])[0].id,"c")],
["related unique tags",()=>assert.deepEqual(I.related({id:"a",tags:["x"]},[{id:"b",name:"B",tags:["x","x"]}])[0].shared,["x"])]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
