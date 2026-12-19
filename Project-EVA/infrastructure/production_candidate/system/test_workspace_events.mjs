// Execute the shipped inline script, with a minimal DOM and mocked fetch.
// This is not a browser, layout, or live network test.
import {test} from "node:test";
import assert from "node:assert/strict";
import vm from "node:vm";
import {readFileSync} from "node:fs";
const html=readFileSync(new URL("./workspace_system.html",import.meta.url),"utf8");
const source=html.split("<script>")[1].split("</script>")[0];
function fixture(){
 const elements=new Map();
 function get(id){
  if(!elements.has(id))elements.set(id,{id,open:false,disabled:false,value:"",textContent:"",innerHTML:"",
   classList:{add(){},remove(){}},replaceChildren(){},querySelector(){return get("primary")},querySelectorAll(){return []},
   addEventListener(){},close(){this.open=false},showModal(){this.open=true}});
  return elements.get(id);
 }
 const ctx=vm.createContext({document:{getElementById:get},fetch:async()=>{throw Error("unexpected fetch")},console});
 vm.runInContext(source,ctx);
 return {ctx,get,eval:code=>vm.runInContext(code,ctx)};
}
test("reject absolute and protocol-relative API URLs before fetch",async()=>{
 const f=fixture();let calls=0;f.ctx.fetch=async()=>{calls++};
 for(const path of ["https://external.invalid","//external.invalid","/\\external.invalid","/a\nb"])await assert.rejects(f.eval(`api(${JSON.stringify(path)})`),/非法/);
 assert.equal(calls,0);
});
test("session reset clears query and pending dialog state",()=>{
 const f=fixture();f.eval('token="old";metadataQuery={query:"private"};searchQuery="private";pendingBatch={library:"x"};action=()=>{};resultTotal=10;clearSession()');
 assert.equal(f.eval("token"),"");assert.equal(f.eval("metadataQuery"),null);assert.equal(f.eval("searchQuery"),"");assert.equal(f.eval("pendingBatch"),null);assert.equal(f.eval("action"),null);assert.equal(f.eval("resultTotal"),null);
});
test("JSON response from expired session cannot update state",async()=>{
 const f=fixture();f.eval('token="old"');
 let finish,started;const began=new Promise(r=>started=r);
 f.ctx.fetch=async()=>({ok:true,status:200,json:()=>{started();return new Promise(r=>finish=r)}});
 const promise=f.eval('j("/documents")');await began;f.eval('clearSession();token="new"');finish({private:"old"});await assert.rejects(promise,/会话已变化/);
});
test("failed library switch clears prior selection and visible document",async()=>{
 const f=fixture();f.eval('token="old";lib={id:"old",role:"owner"};detail={document:{id:"secret"}};selected="secret";rows=[{id:"secret"}];metadataQuery={query:"private"}');
 f.ctx.fetch=async()=>({ok:false,status:503,json:async()=>({detail:"unavailable"})});
 await assert.rejects(f.eval('chooseLib({id:"new",role:"owner"})'),/unavailable/);
 assert.equal(f.eval("detail"),null);assert.equal(f.eval("selected"),null);assert.equal(f.eval("rows.length"),0);
 assert.equal(f.eval("metadataQuery"),null);assert.doesNotMatch(f.get("reader").innerHTML,/secret/);
});
test("partial document detail failure does not commit incomplete state",async()=>{
 const f=fixture();f.eval('token="old";selected="doc"');
 f.ctx.fetch=async path=>path.endsWith("/details")?{ok:true,status:200,json:async()=>({document:{id:"doc",name:"doc.md"}})}:{ok:false,status:503,json:async()=>({detail:"unavailable"})};
 await assert.rejects(f.eval("loadDoc()"),/unavailable/);assert.equal(f.eval("detail"),null);
});
test("PDF safe wrapper forwards event and prevents concurrent actions",async()=>{
 const f=fixture();
 // Extract the local wrapper verbatim, retaining its lexical dependencies.
 const wrapper=source.match(/function safe\(fn\)\{return async\(\.\.\.args\)=>\{[^\n]+\}/)[0];
 const harness=vm.runInContext(`(()=>{let pdfBusy=false,d={open:true};${wrapper};return safe})()`,f.ctx);
 let finish,calls=0;const cb=harness(async e=>{calls++;assert.equal(e.pointerId,42);await new Promise(r=>finish=r)});
 const first=cb({pointerId:42});await cb({pointerId:99});assert.equal(calls,1);finish();await first;
});

test("approval defaults to no mutation and revoke calls only revoke endpoint",async()=>{
 const f=fixture();const calls=[];f.ctx.fetch=async(path,opts)=>{calls.push([path,JSON.parse(opts.body)]);return {ok:true,status:200,json:async()=>({state:"REVOKED"})}};
 f.eval('token="test";approvalDialog("rule",{matched:1,changes:[{name:"<unsafe>"}],body_unavailable:0,expires_at:1000,run_id:"receipt",preview_digest:"digest"},"approval")');
 assert.match(f.get("fields").innerHTML,/&lt;unsafe&gt;/);
 await f.eval("action()");assert.equal(calls.length,0);
 f.get("approvalChoice").value="revoke";await f.eval("action()");
 assert.deepEqual(calls,[["/rules/rule/revoke",{run_id:"receipt",preview_digest:"digest"}]]);
});
test("event subscription cancellation uses subscription ID, not preview job ID",async()=>{
 const f=fixture();const calls=[];f.eval('token="test";lib={id:"lib",role:"owner"}');
 f.ctx.fetch=async(path,opts)=>{calls.push([path,opts.method]);return {ok:true,status:200,json:async()=>path.endsWith("/rules")?[{id:"rule",name:"Rule",revision:0}]:path.endsWith("/event-subscriptions")?{results:[{id:"sub",state:"WAITING",job_id:null}]}:{state:"CANCELLED"}}};
 await f.get("eventRules").onclick();f.get("eventRule").value="rule";await f.eval("action()");
 f.get("eventChoice").value="sub";await f.eval("action()");
 assert.deepEqual(calls.at(-1),["/system/rules/rule/event-subscriptions/sub/cancel","POST"]);
});

test("manual rule preview uses shared explicit approval dialog",async()=>{
 const f=fixture();const calls=[];f.eval('token="test";lib={id:"lib",role:"owner"}');
 f.ctx.fetch=async(path,opts)=>{calls.push([path,opts.method]);return {ok:true,status:200,json:async()=>path.endsWith("/rules")?[{id:"rule",name:"Rule"}]:{matched:1,changes:[],body_unavailable:0,expires_at:1000,run_id:"receipt",preview_digest:"digest"}}};
 await f.get("rules").onclick();f.get("ruleChoice").value="rule";await f.eval("action()");
 assert.match(f.get("fields").innerHTML,/审批截止/);await f.eval("action()");
 assert.equal(calls.length,2);
 f.get("approvalChoice").value="revoke";await f.eval("action()");
 assert.deepEqual(calls.at(-1),["/rules/rule/revoke","POST"]);
});
test("scheduled approval is explicit and validates delay",async()=>{
 const f=fixture();const calls=[];f.ctx.fetch=async(path,opts)=>{calls.push([path,JSON.parse(opts.body)]);return {ok:true,status:200,json:async()=>({})}};
 f.eval('token="test";approvalDialog("rule",{matched:1,changes:[],body_unavailable:0,expires_at:1000,run_id:"receipt",preview_digest:"digest"},"schedule",true)');
 await f.eval("action()");assert.equal(calls.length,0);
 f.get("approvalChoice").value="schedule";f.get("delayMinutes").value="1441";
 await assert.rejects(f.eval("action()"),/非法延迟/);assert.equal(calls.length,0);
 f.get("delayMinutes").value="5";await f.eval("action()");
 assert.deepEqual(calls,[["/system/rules/rule/schedule",{run_id:"receipt",preview_digest:"digest",delay_ms:300000}]]);
});
