export type Library={id:string;name:string;role:"owner"|"editor"|"reader"};
export type Group={id:string;name:string;parent_id:string|null};
export type Smart={id:string;name:string;query:string;revision:number};
export type Doc={id:string;name:string;revision:number;trashed?:boolean};
export type Detail={document:Doc;placements:{id:string;name:string}[];versions:{number:number;sha256:string}[]};
export type Org={tags:string[];favorite:boolean;comment:string;rating:number};
export type Results={results:Doc[];total:number;body_unavailable:number};
export class ApiError extends Error {constructor(public status:number,message:string){super(message)}}
export class Api {
  constructor(private transport:typeof fetch=fetch){}
  async request<T>(path:string,token:string|null,signal?:AbortSignal,method="GET",body?:unknown,partHash?:string):Promise<T>{
    if(!path.startsWith("/")||path.startsWith("//")||path.includes("\\\\"))throw new Error("Invalid API path");
    const headers:Record<string,string>={};
    if(token)headers.Authorization=`Bearer ${token}`;
    if(partHash!==undefined){if(!(body instanceof ArrayBuffer)||! /^[a-f0-9]{64}$/.test(partHash))throw new Error("Invalid upload part");headers["Content-Type"]="application/octet-stream";headers["X-Content-SHA256"]=partHash}else if(body!==undefined)headers["Content-Type"]="application/json";
    const res=await this.transport(path,{method,headers,body:partHash!==undefined?body as ArrayBuffer:body===undefined?undefined:JSON.stringify(body),signal,cache:"no-store",credentials:"same-origin",redirect:"error"});
    if(!res.ok){let message=`HTTP ${res.status}`;try{const j=await res.json();if(typeof j.detail==="string")message=j.detail}catch{}throw new ApiError(res.status,message)}
    return await res.json() as T;
  }
  async png(path:string,token:string|null,signal:AbortSignal):Promise<Blob>{
    if(!path.startsWith("/")||path.startsWith("//")||path.includes("\\"))throw new Error("Invalid API path");
    const headers:Record<string,string>={};if(token)headers.Authorization=`Bearer ${token}`;
    const res=await this.transport(path,{headers,signal,cache:"no-store",credentials:"same-origin",redirect:"error"});
    if(!res.ok)throw new ApiError(res.status,`HTTP ${res.status}`);
    if(res.headers.get("content-type")?.split(";")[0]!=="image/png")throw Error("Invalid image response");
    const blob=await res.blob();
    if(blob.size>32*1024*1024||blob.size<8)throw Error("Invalid image size");
    const sig=new Uint8Array(await blob.slice(0,8).arrayBuffer());
    if(sig.some((v,i)=>v!==[137,80,78,71,13,10,26,10][i]))throw Error("Invalid PNG signature");
    return blob;
  }

}
export const segment=(s:string)=>encodeURIComponent(s);
