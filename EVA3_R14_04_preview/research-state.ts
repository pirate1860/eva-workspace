import {pages,sourceHash,type PdfState} from "./pdf-state";
export type Excerpt={schema:1;id:string;documentSha256:string;page:number;line:number;wordIndexes:number[];quote:string;rects:number[][];coordinateSystem:"normalized top-left"};
export type Snapshot={schema:1;documentSha256:string;excerpts:Excerpt[];reading:Pick<PdfState,"page"|"zoom"|"mode"|"thumbs">|null};
export function excerpt(page:number,line:number,word:number):Excerpt{
 const w=pages[page-1]?.lines[line]?.[word];if(!w)throw Error("invalid source");
 return {schema:1,id:`${page}:${line}:${word}`,documentSha256:sourceHash,page,line,wordIndexes:[word],quote:w.text,rects:[w.rect],coordinateSystem:"normalized top-left"};
}
export function snapshot(excerpts:Excerpt[],pdf:PdfState):Snapshot{
 const {page,zoom,mode,thumbs}=pdf;return {schema:1,documentSha256:sourceHash,excerpts,reading:{page,zoom,mode,thumbs}};
}
