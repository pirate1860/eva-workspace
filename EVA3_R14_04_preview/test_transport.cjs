const fs=require("node:fs"),A=require("node:assert/strict"),ts=require(process.env.TYPESCRIPT_PATH||"typescript");
require.extensions[".ts"]=(m,f)=>m._compile(ts.transpileModule(fs.readFileSync(f,"utf8"),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,esModuleInterop:true}}).outputText,f);
const {requestJSON,ApiError}=require("./api-transport.ts");
const {loadCatalog}=require("./catalog.ts"),{requestMetadata,MetadataConflict}=require("./remote-metadata.ts"),{requestReading,ReadingConflict}=require("./remote-reading.ts"),{requestResearch,ResearchConflict}=require("./remote-research.ts");
const path="/api/library/catalog",opts={limit:32};
const response=(data,init={})=>new Response(data,{headers:{"Content-Type":"application/json"},...init});
const original=global.fetch;
async function check(name,fn){try{await fn();console.log("PASS "+name)}finally{global.fetch=original}}
async function main(){
 await check("UTF-8 JSON and same-origin request",async()=>{global.fetch=async(p,o)=>{A.equal(p,path);A.equal(o.credentials,"same-origin");A.equal(o.redirect,"error");A.equal(o.method,"GET");return response('{"name":"资料"}')};A.deepEqual(await requestJSON(path,opts),{name:"资料"})});
 await check("unapproved path rejected before fetch",async()=>{global.fetch=()=>{throw Error("unexpected fetch")};await A.rejects(()=>requestJSON("https://example.com",opts),/invalid API path/)});
 await check("declared size rejected before reading",async()=>{let canceled=false;global.fetch=async()=>response(new ReadableStream({cancel(){canceled=true}}),{headers:{"Content-Type":"application/json","Content-Length":"33"}});await A.rejects(()=>requestJSON(path,opts),/too large/);A.equal(canceled,true)});
 await check("stream byte limit cancels oversized response",async()=>{let canceled=false;global.fetch=async()=>response(new ReadableStream({pull(c){c.enqueue(new Uint8Array(20))},cancel(){canceled=true}}));await A.rejects(()=>requestJSON(path,opts),/too large/);A.equal(canceled,true)});
 await check("invalid UTF-8 rejected",async()=>{global.fetch=async()=>response(Uint8Array.of(0xff));await A.rejects(()=>requestJSON(path,opts),TypeError)});
 await check("malformed JSON rejected",async()=>{global.fetch=async()=>response("{");await A.rejects(()=>requestJSON(path,opts),SyntaxError)});
 await check("wrong MIME rejected and canceled",async()=>{let canceled=false;global.fetch=async()=>response(new ReadableStream({cancel(){canceled=true}}),{headers:{"Content-Type":"application/json-invalid"}});await A.rejects(()=>requestJSON(path,opts),/invalid JSON/);A.equal(canceled,true)});
 await check("HTTP error cancels response",async()=>{let canceled=false;global.fetch=async()=>response(new ReadableStream({cancel(){canceled=true}}),{status:503});await A.rejects(()=>requestJSON(path,opts),e=>e instanceof ApiError&&e.status===503);A.equal(canceled,true)});
 await check("conflict types preserved across clients",async()=>{global.fetch=async()=>response("{}",{status:409});await A.rejects(()=>requestMetadata("d02"),MetadataConflict);await A.rejects(()=>requestReading(),ReadingConflict);await A.rejects(()=>requestResearch(),ResearchConflict)});
 await check("write network error is not retried",async()=>{let calls=0;global.fetch=async(p,o)=>{calls++;A.equal(o.method,"PUT");A.equal(o.headers["X-EVA-Request"],"metadata");throw Error("network")};await A.rejects(()=>requestJSON("/api/library/metadata/d02",{body:{},header:"metadata",limit:32}),/network/);A.equal(calls,1)});
 await check("oversized outgoing payload rejected",async()=>{global.fetch=()=>{throw Error("unexpected fetch")};await A.rejects(()=>requestJSON("/api/research/snapshot",{body:"x".repeat(1048576),header:"snapshot",limit:32}),/request too large/)});
 await check("catalog decoder still rejects wrong identity",async()=>{global.fetch=async()=>response(JSON.stringify({schema:1,source:"wrong",documents:[]}));await A.rejects(loadCatalog,/invalid catalog/)});
}
main().catch(e=>{console.error(e);process.exitCode=1});
