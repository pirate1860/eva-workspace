const assert=require("node:assert/strict"),R=require("./reader-model.js");
const checks=[
["empty",()=>assert.equal(R.kind(null),"empty")],
["sample PDF",()=>assert.equal(R.kind({kind:"PDF"}),"sample")],
["local PDF",()=>assert.equal(R.kind({kind:"PDF",pdfUrl:"blob:local"}),"pdf")],
["markdown",()=>assert.equal(R.kind({kind:"Markdown"}),"markdown")],
["text",()=>assert.equal(R.kind({kind:"Text"}),"text")],
["zoom min",()=>assert.equal(R.zoom(20),60)],
["zoom max",()=>assert.equal(R.zoom(200),180)],
["zoom invalid",()=>assert.equal(R.zoom(NaN),100)],
["heading",()=>assert.deepEqual(R.blocks("# 标题\n\n正文"),[{tag:"h1",text:"标题"},{tag:"p",text:"正文"}])],
["subheading",()=>assert.equal(R.blocks("## 章节")[0].tag,"h2")],
["literal markup",()=>assert.equal(R.blocks("<script>alert(1)</script>")[0].text,"<script>alert(1)</script>")],
["blank",()=>assert.deepEqual(R.blocks(" \n\n "),[])],
["PDF signature",()=>assert.equal(R.pdfHeader(Buffer.from("%PDF-1.7")),true)],
["truncated PDF",()=>assert.equal(R.pdfHeader(Buffer.from("%PDF")),false)],
["invalid signature",()=>assert.equal(R.pdfHeader(Buffer.from("hello")),false)]
];for(const [n,f] of checks){f();console.log("PASS "+n)}
