const assert=require("node:assert/strict");
const crypto=require("node:crypto");
const {Api,ApiError}=require("./eva-api.js");
(async()=>{
let calls=[];
function fake(responses){return async(path,init)=>{calls.push({path,method:init.method,headers:init.headers,body:init.body});
  const r=responses[path]||{status:200,body:{}};return {ok:r.status<400,status:r.status,json:async()=>r.body,blob:async()=>"",headers:{get:()=>null}}}}
/* 1. 登录成功后带上 Bearer */
calls=[];let api=new Api({fetch:fake({"/auth/login":{status:200,body:{access_token:"T1"}}})});
await api.login("owner","secret");assert.equal(api.token,"T1");assert.equal(calls[0].headers.Authorization,undefined,"登录请求不带旧 token");
await api.get("/libraries");assert.equal(calls[1].headers.Authorization,"Bearer T1");assert.equal(calls[0].body,JSON.stringify({username:"owner",password:"secret"}));
/* 2. 登录失败提示 */
api=new Api({fetch:fake({"/auth/login":{status:401,body:{detail:"invalid credentials"}}})});
await assert.rejects(api.login("owner","bad"),e=>e instanceof ApiError&&e.status===401&&e.message==="用户名或密码错误");
/* 3. 401 触发登出回调；409/404 映射成中文 */
let kicked=0;api=new Api({fetch:fake({"/x":{status:401,body:{detail:"authentication required"}}}),onUnauthorized:()=>kicked++});api.setToken("T");
await assert.rejects(api.get("/x"),e=>e.status===401);assert.equal(kicked,1);
api=new Api({fetch:fake({"/y":{status:409,body:{detail:"state conflict"}}})});
await assert.rejects(api.get("/y"),e=>e.message==="内容已被其他操作修改，请刷新后重试");
api=new Api({fetch:fake({"/z":{status:404,body:{detail:"resource not found"}}})});
await assert.rejects(api.get("/z"),e=>e.message==="资源不存在或没有权限访问");
/* 4. 分片上传：2.5 MiB -> 3 片，长度与校验和正确 */
calls=[];api=new Api({fetch:fake({"/uploads":{status:200,body:{id:"s"}}})});const size=Math.floor(2.5*1024*1024);const bytes=new Uint8Array(size);for(let i=0;i<size;i++)bytes[i]=i%251;
const file={name:"大文件.bin",size:bytes.length,arrayBuffer:async()=>bytes.buffer};
const id=await api.upload({libraryId:"L",groupId:"G",file});
calls=calls.filter(c=>c.path==="/uploads"||c.path.startsWith("/uploads/s/"));
const start=calls.find(c=>c.path==="/uploads");assert.equal(JSON.parse(start.body).sha256,crypto.createHash("sha256").update(bytes).digest("hex"));
const parts=calls.filter(c=>c.method==="PUT");assert.equal(parts.length,3);
const lens=[1048576,1048576,Math.floor(0.5*1024*1024)];
parts.forEach((c,i)=>{assert.equal(c.path,"/uploads/s/parts/"+i);assert.equal(c.body.byteLength,lens[i]);assert.equal(c.headers["X-Content-SHA256"],crypto.createHash("sha256").update(bytes.subarray(i*1048576,i*1048576+lens[i])).digest("hex"));assert.equal(c.headers["Content-Type"],"application/octet-stream")});
assert.equal(calls.at(-1).path,"/uploads/s/complete");
/* 5. 空文件：0 片 */
calls=[];api=new Api({fetch:fake({})});
await api.upload({libraryId:"L",groupId:"G",file:{name:"空.txt",size:0,arrayBuffer:async()=>new ArrayBuffer(0)}});
assert.equal(calls.filter(c=>c.method==="PUT").length,0);
console.log("test_api: PASS");
})().catch(e=>{console.error(e);process.exit(1)});
