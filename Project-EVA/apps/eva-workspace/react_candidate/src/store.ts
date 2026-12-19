import {Api,ApiError,segment,type Library,type Group,type Smart,type Doc,type Detail,type Org,type Results} from "./api.js";
export type View={kind:"group"|"smart";id:string}|{kind:"favorites"|"trash"}|{kind:"search";query:string};
export type Annotation={id:string;page:number;kind:"highlight"|"note";x:number;y:number;w:number;h:number;note:string};
export type Job={id:string;kind:string;state:string;attempt:number;max_attempts:number;error_code:string|null};
export type JobList={results:Job[];truncated:boolean};
export type Pdf={annotations:Annotation[];revision:number;pages:number;page:number;image:Blob|null};
export type Extraction={revision:number;state:string;text:string;mime:string};
export type Intelligence={source_ready:boolean;eligible:number;body_unavailable:number;algorithm:string;related:{id:string;name:string;score:number;shared_terms:string[]}[];classifications:{id:string;name:string;score:number;examples:{id:string;name:string;score:number}[]}[]};
export type State={jobs:JobList|null;intelligence:Intelligence|null;pdf:Pdf|null;extraction:Extraction|null;username:string;libraries:Library[];library:Library|null;groups:Group[];smart:Smart[];view:View|null;rows:Doc[];total:number;selected:string|null;detail:Detail|null;org:Org|null;text:string|null;busy:boolean;error:string};
const empty=():State=>({username:"",libraries:[],library:null,groups:[],smart:[],view:null,rows:[],total:0,selected:null,detail:null,org:null,text:null,pdf:null,extraction:null,intelligence:null,jobs:null,busy:false,error:""});
export class Store {
 private writing=false;private token:string|null=null;private state=empty();private listeners=new Set<()=>void>();private generation=0;private controller:AbortController|null=null;
 constructor(private api=new Api()){}
 snapshot=()=>this.state;
 subscribe=(fn:()=>void)=>{this.listeners.add(fn);return ()=>{this.listeners.delete(fn)}};
 private patch(p:Partial<State>){this.state={...this.state,...p};for(const fn of this.listeners)fn()}
 private begin(){this.controller?.abort();this.controller=new AbortController();const g=++this.generation;this.patch({busy:true,error:""});return {g,signal:this.controller.signal}}
 private active(g:number){return g===this.generation}
 private clear(){this.controller?.abort();this.generation++;this.token=null;this.state=empty();this.patch({})}
 private async run(fn:(g:number,signal:AbortSignal)=>Promise<void>){const {g,signal}=this.begin();try{await fn(g,signal)}catch(e){if(this.active(g)){if(e instanceof ApiError&&e.status===401){this.clear();this.patch({error:"会话已失效，请重新登录"})}else this.patch({error:e instanceof Error?e.message:"请求失败"})}}finally{if(this.active(g))this.patch({busy:false})}}
 private req<T>(path:string,signal:AbortSignal,method="GET",body?:unknown){return this.api.request<T>(path,this.token,signal,method,body)}
 login(username:string,password:string){this.clear();return this.run(async(g,s)=>{const r=await this.req<{access_token:string}>("/auth/login",s,"POST",{username,password});if(!this.active(g))return;this.token=r.access_token;this.patch({username});const libs=await this.req<Library[]>("/libraries",s);if(!this.active(g))return;this.patch({libraries:libs});if(libs[0])await this.loadLibrary(libs[0],g,s)})}
 async logout(){const token=this.token;this.clear();if(token)try{await this.api.request("/auth/logout",token,undefined,"POST")}catch{/* local session already cleared */}}
 chooseLibrary(id:string){if(this.writing)return Promise.resolve();const lib=this.state.libraries.find(x=>x.id===id);if(!lib)return Promise.resolve();return this.run((g,s)=>this.loadLibrary(lib,g,s))}
 private async loadLibrary(lib:Library,g:number,s:AbortSignal){this.patch({library:lib,groups:[],smart:[],view:null,rows:[],total:0,selected:null,detail:null,org:null,text:null,pdf:null,extraction:null,intelligence:null,jobs:null});const [groups,smart]=await Promise.all([this.req<Group[]>(`/libraries/${segment(lib.id)}/tree`,s),this.req<Smart[]>(`/libraries/${segment(lib.id)}/smart-groups`,s)]);if(!this.active(g))return;this.patch({groups,smart});await this.loadView(groups[0]?{kind:"group",id:groups[0].id}:{kind:"trash"},g,s)}
 chooseView(view:View){if(this.writing)return Promise.resolve();if(!this.state.library)return Promise.resolve();return this.run((g,s)=>this.loadView(view,g,s))}
 private async loadView(view:View,g:number,s:AbortSignal,retain?:string|null){const lib=this.state.library;if(!lib)return;this.patch({view,rows:[],total:0,selected:null,detail:null,org:null,text:null,pdf:null,extraction:null,intelligence:null,jobs:null});let rows:Doc[],total:number;
 if(view.kind==="search"||view.kind==="smart"){const r=view.kind==="search"?await this.req<Results>("/search",s,"POST",{library_id:lib.id,query:view.query,limit:100}):await this.req<Results>(`/smart-groups/${segment(view.id)}/results?limit=100`,s);rows=r.results;total=r.total}
 else{rows=await this.req<Doc[]>(view.kind==="group"?`/groups/${segment(view.id)}/documents`:`/libraries/${segment(lib.id)}/${view.kind}`,s);total=rows.length}
 if(!this.active(g))return;this.patch({rows,total});const key=rows.find(d=>d.id===retain)?.id??rows[0]?.id;if(key)await this.loadDoc(key,g,s)}
 select(id:string){if(this.writing)return Promise.resolve();if(!this.state.rows.some(d=>d.id===id))return Promise.resolve();return this.run((g,s)=>this.loadDoc(id,g,s))}
 private async loadDoc(id:string,g:number,s:AbortSignal){this.patch({selected:id,detail:null,org:null,text:null,pdf:null,extraction:null,intelligence:null,jobs:null});const d=await this.req<Detail>(`/documents/${segment(id)}/details`,s);if(!this.active(g))return;this.patch({detail:d});if(d.document.trashed)return;
 const org=await this.req<Org>(`/documents/${segment(id)}/organization`,s);if(!this.active(g))return;this.patch({org});
 if(/\.(txt|md|csv|json|log|xml|yaml|yml)$/i.test(d.document.name)){const t=await this.req<{text:string}>(`/documents/${segment(id)}`,s);if(this.active(g))this.patch({text:t.text})}}
 refresh(){if(this.writing)return Promise.resolve();const v=this.state.view,id=this.state.selected;return v?this.run((g,s)=>this.loadView(v,g,s,id)):Promise.resolve()}
 save(text:string,expected:number,id:string){const d=this.state.detail?.document,v=this.state.view;if(this.state.busy||!d||!v||d.id!==id||d.revision!==expected||d.trashed||this.state.library?.role==="reader")return Promise.resolve();this.writing=true;return this.run(async(g,s)=>{await this.req(`/documents/${segment(id)}/content`,s,"PUT",{text,expected_revision:expected});if(this.active(g))await this.loadView(v,g,s,id)}).finally(()=>{this.writing=false})}
 createGroup(name:string,parentId:string|null){
 const lib=this.state.library;if(this.state.busy||this.writing||!lib||lib.role==="reader"||!name.trim()||(parentId!==null&&!this.state.groups.some(x=>x.id===parentId)))return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 const created=await this.req<{id:string}>(`/libraries/${segment(lib.id)}/groups`,s,"POST",{name:name.trim(),parent_id:parentId});
 if(!this.active(g))return;
 const groups=await this.req<Group[]>(`/libraries/${segment(lib.id)}/tree`,s);
 if(!this.active(g))return;
 this.patch({groups});await this.loadView({kind:"group",id:created.id},g,s);
 }).finally(()=>{this.writing=false})}
 setTags(tags:string[],id:string,revision:number){
 const d=this.state.detail?.document,v=this.state.view;
 if(this.state.busy||this.writing||!d||!v||d.id!==id||d.revision!==revision||d.trashed||!this.state.library||this.state.library.role==="reader")return Promise.resolve();
 const vals=[...new Set(tags.map(x=>x.trim()).filter(Boolean))];
 if(vals.length>100||vals.some(x=>x.length>128)){this.patch({error:"标签数量或长度超限"});return Promise.resolve()}
 this.writing=true;return this.run(async(g,s)=>{
 await this.req(`/documents/${segment(id)}/tags`,s,"PUT",{tags:vals});
 if(this.active(g))await this.loadView(v,g,s,id);
 }).finally(()=>{this.writing=false})}

 async importFile(file:Pick<File,"name"|"size"|"arrayBuffer">){
 const lib=this.state.library,v=this.state.view;
 if(this.state.busy||this.writing||!lib||lib.role==="reader"||v?.kind!=="group")return;
 if(file.size>32*1024*1024||file.size<=0){this.patch({error:"文件大小必须为 1 字节至 32 MiB"});return}
 this.writing=true;
 return this.run(async(g,s)=>{
 const hash=async(b:ArrayBuffer)=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
 const bytes=await file.arrayBuffer();
 if(!this.active(g))return;
 if(bytes.byteLength!==file.size)throw Error("文件大小已变化");
 const sha256=await hash(bytes),part_size=1024*1024;
 if(!this.active(g))return;
 const upload=await this.req<{id:string}>("/uploads",s,"POST",{library_id:lib.id,group_id:v.id,name:file.name,size:file.size,sha256,part_size});
 for(let n=0;n<Math.ceil(file.size/part_size);n++){
 if(!this.active(g))return;
 const part=bytes.slice(n*part_size,Math.min(bytes.byteLength,(n+1)*part_size));
 const digest=await hash(part);if(!this.active(g))return;
 await this.api.request(`/uploads/${segment(upload.id)}/parts/${n}`,this.token,s,"PUT",part,digest);
 }
 if(!this.active(g))return;
 const done=await this.req<{document_id:string}>(`/uploads/${segment(upload.id)}/complete`,s,"POST");
 if(this.active(g))await this.loadView(v,g,s,done.document_id);
 }).finally(()=>{this.writing=false})
 }
 setFavorite(favorite:boolean,id:string){
 const d=this.state.detail?.document,v=this.state.view;
 if(this.state.busy||this.writing||!v||!d||d.trashed||d.id!==id)return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 await this.req(`/documents/${segment(id)}/favorite`,s,"PUT",{favorite});
 if(this.active(g))await this.loadView(v,g,s,id)
 }).finally(()=>{this.writing=false})
 }
 setProperties(comment:string,rating:number,id:string,revision:number){
 const d=this.state.detail?.document,v=this.state.view;
 if(this.state.busy||this.writing||!v||!d||d.trashed||d.id!==id||d.revision!==revision||!this.state.library||this.state.library.role==="reader")return Promise.resolve();
 if(comment.length>4096||!Number.isInteger(rating)||rating<0||rating>5){this.patch({error:"备注或评分无效"});return Promise.resolve()}
 this.writing=true;return this.run(async(g,s)=>{
 await this.req(`/documents/${segment(id)}/properties`,s,"PUT",{comment,rating});
 if(this.active(g))await this.loadView(v,g,s,id)
 }).finally(()=>{this.writing=false})
 }

 openPdf(page=0){
 const d=this.state.detail?.document;
 if(this.writing||!d||d.trashed||!d.name.toLowerCase().endsWith(".pdf")||!Number.isInteger(page)||page<0)return Promise.resolve();
 return this.run(async(g,s)=>{
 this.patch({pdf:null,extraction:null,intelligence:null});
 const meta=await this.req<{revision:number;pages:number}>(`/documents/${segment(d.id)}/pdf`,s);
 if(!this.active(g))return;
 if(meta.revision!==d.revision)throw Error("文档版本已变化，请刷新");
 if(!Number.isInteger(meta.pages)||meta.pages<1||meta.pages>100||page>=meta.pages)throw Error("页面超出范围");
 const image=await this.api.png(`/documents/${segment(d.id)}/pdf/pages/${page}?revision=${d.revision}`,this.token,s);
 if(!this.active(g))return;
 const annotations=await this.req<Annotation[]>(`/documents/${segment(d.id)}/pdf/annotations?revision=${d.revision}`,s);
 if(this.active(g))this.patch({pdf:{revision:d.revision,pages:meta.pages,page,image,annotations}});
 })
 }
 previewExtraction(){
 const d=this.state.detail?.document;if(this.writing||!d||d.trashed)return Promise.resolve();
 return this.run(async(g,s)=>{
 this.patch({extraction:null,pdf:null});
 const x=await this.req<Extraction>(`/documents/${segment(d.id)}/extraction`,s);
 if(!this.active(g))return;
 if(x.revision!==d.revision)throw Error("文档版本已变化，请刷新");
 if(typeof x.text!=="string"||x.text.length>500000)throw Error("正文预览无效");
 this.patch({extraction:x});
 })
 }

 loadIntelligence(){
 const d=this.state.detail?.document;if(this.writing||!d||d.trashed)return Promise.resolve();
 return this.run(async(g,s)=>{
 this.patch({intelligence:null});
 const result=await this.req<Intelligence>(`/documents/${segment(d.id)}/intelligence`,s);
 if(this.active(g))this.patch({intelligence:result});
 })
 }
 classify(groupId:string,id:string,revision:number){
 const d=this.state.detail?.document,v=this.state.view;
 if(this.state.busy||this.writing||!v||!d||d.trashed||d.id!==id||d.revision!==revision||!this.state.library||this.state.library.role==="reader"||!this.state.intelligence?.classifications.some(x=>x.id===groupId)||!this.state.groups.some(x=>x.id===groupId))return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 await this.req(`/system/documents/${segment(id)}/classify`,s,"POST",{group_id:groupId,expected_revision:revision});
 if(this.active(g))await this.loadView(v,g,s,id);
 }).finally(()=>{this.writing=false})
 }

 changePlacement(kind:"move"|"replicate"|"duplicate"|"remove",id:string,revision:number,source:string|null,target:string|null){
 const d=this.state.detail?.document,v=this.state.view,lib=this.state.library;
 if(this.state.busy||this.writing||!v||!d||d.trashed||d.id!==id||d.revision!==revision||!lib||lib.role==="reader")return Promise.resolve();
 const placements=this.state.detail?.placements??[];
 if((kind==="move"||kind==="remove")&&(!source||!placements.some(x=>x.id===source)||!this.state.groups.some(x=>x.id===source)))return Promise.resolve();
 if(kind!=="remove"&&(!target||!this.state.groups.some(x=>x.id===target)))return Promise.resolve();
 if(kind==="move"&&source===target)return Promise.resolve();
 if(kind==="replicate"&&placements.some(x=>x.id===target))return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 const base=`/documents/${segment(id)}`;
 let selected=id;
 if(kind==="move")await this.req(base+"/move",s,"POST",{source_group_id:source,target_group_id:target});
 else if(kind==="remove")await this.req(base+`/placements/${segment(source!)}`,s,"DELETE");
 else if(kind==="replicate")await this.req(base+"/replicate",s,"POST",{group_id:target});
 else selected=(await this.req<{id:string}>(base+"/duplicate",s,"POST",{group_id:target})).id;
 if(this.active(g))await this.loadView(kind==="remove"?v:{kind:"group",id:target!},g,s,selected);
 }).finally(()=>{this.writing=false})
 }

 addAnnotation(input:Omit<Annotation,"id"|"page">,id:string,revision:number,page:number){
 const d=this.state.detail?.document,pdf=this.state.pdf;
 if(this.state.busy||this.writing||!d||d.trashed||d.id!==id||d.revision!==revision||pdf?.revision!==revision||pdf.page!==page||!this.state.library||this.state.library.role==="reader")return Promise.resolve();
 const {x,y,w,h,note,kind}=input;
 if(![x,y,w,h].every(Number.isFinite)||x<0||y<0||w<=0||h<=0||x+w>1||y+h>1||note.length>4096||!(kind==="note"||kind==="highlight")){this.patch({error:"标注范围或内容无效"});return Promise.resolve()}
 this.writing=true;return this.run(async(g,s)=>{
 const base=`/documents/${segment(id)}/pdf/annotations`;
 await this.req(base,s,"POST",{...input,page,expected_revision:revision});
 if(!this.active(g))return;
 const annotations=await this.req<Annotation[]>(base+`?revision=${revision}`,s);
 if(this.active(g))this.patch({pdf:{...pdf,annotations}});
 }).finally(()=>{this.writing=false})
 }
 deleteAnnotation(aid:string,id:string,revision:number){
 const d=this.state.detail?.document,pdf=this.state.pdf;
 if(this.state.busy||this.writing||!d||d.trashed||d.id!==id||d.revision!==revision||pdf?.revision!==revision||!pdf.annotations.some(a=>a.id===aid&&a.page===pdf.page)||!this.state.library||this.state.library.role==="reader")return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 const base=`/documents/${segment(id)}/pdf/annotations`;
 await this.req(base+`/${segment(aid)}?revision=${revision}`,s,"DELETE");
 if(!this.active(g))return;
 const annotations=await this.req<Annotation[]>(base+`?revision=${revision}`,s);
 if(this.active(g))this.patch({pdf:{...pdf,annotations}});
 }).finally(()=>{this.writing=false})
 }
 loadJobs(){
 const d=this.state.detail?.document;if(this.state.busy||this.writing||!d||d.trashed)return Promise.resolve();
 return this.run(async(g,s)=>{
 this.patch({jobs:null});const jobs=await this.req<JobList>(`/system/documents/${segment(d.id)}/jobs`,s);
 if(this.active(g))this.patch({jobs});
 })
 }
 enqueueOcr(id:string,revision:number){
 const d=this.state.detail?.document;
 if(this.state.busy||this.writing||!d||d.trashed||d.id!==id||d.revision!==revision||!d.name.toLowerCase().endsWith(".pdf")||!this.state.library||this.state.library.role==="reader")return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 const base=`/system/documents/${segment(id)}`;
 await this.req(base+"/ocr",s,"POST");
 if(!this.active(g))return;
 const jobs=await this.req<JobList>(base+"/jobs",s);
 if(this.active(g))this.patch({jobs});
 }).finally(()=>{this.writing=false})
 }
 restoreDocument(id:string,groupId:string){
 const d=this.state.detail?.document;
 if(this.state.busy||this.writing||!d?.trashed||d.id!==id||!this.state.library||this.state.library.role==="reader"||!this.state.groups.some(g=>g.id===groupId))return Promise.resolve();
 this.writing=true;return this.run(async(g,s)=>{
 await this.req(`/documents/${segment(id)}/restore`,s,"POST",{group_id:groupId});
 if(this.active(g))await this.loadView({kind:"group",id:groupId},g,s,id);
 }).finally(()=>{this.writing=false})
 }

}
