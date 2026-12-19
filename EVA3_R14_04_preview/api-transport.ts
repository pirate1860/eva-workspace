// Shared bounded same-origin JSON transport. No automatic write retries.
export class ApiError extends Error {
 constructor(public readonly status:number){super("API HTTP "+status)}
}
export async function requestJSON(path:string,options:{body?:unknown;header?:"metadata"|"reading"|"snapshot";limit:number}):Promise<unknown>{
 if(!/^\/api\/(library\/(catalog|metadata\/d0[1-9]|pdf\/d02\/reading)|research\/snapshot)$/.test(path))throw Error("invalid API path");
 const {body,header,limit}=options,write=body!==undefined;
 if(!Number.isSafeInteger(limit)||limit<1||limit>1048576||write!==Boolean(header))throw Error("invalid transport options");
 const payload=write?JSON.stringify(body):undefined;
 if(payload!==undefined&&new TextEncoder().encode(payload).length>1048576)throw Error("request too large");
 const res=await fetch(path,{method:write?"PUT":"GET",credentials:"same-origin",redirect:"error",signal:AbortSignal.timeout(5000),headers:write?{"Content-Type":"application/json","X-EVA-Request":header!}:{},body:payload});
 const cancel=async()=>{try{await res.body?.cancel()}catch{/* preserve original error */}};
 if(!res.ok){await cancel();throw new ApiError(res.status)}
 if(res.headers.get("content-type")?.split(";")[0].trim().toLowerCase()!=="application/json"||!res.body){await cancel();throw Error("invalid JSON response")}
 const length=res.headers.get("content-length");
 if(length!==null&&(!/^\d+$/.test(length)||Number(length)>limit)){await cancel();throw Error("response too large or invalid length")}
 const reader=res.body.getReader();let size=0;const chunks:Uint8Array[]=[];
 try{
  while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>limit)throw Error("response too large");chunks.push(value)}
 }finally{try{await reader.cancel()}catch{/* preserve original error */}reader.releaseLock()}
 const bytes=new Uint8Array(size);let offset=0;
 for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.byteLength}
 return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes));
}
