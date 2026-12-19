"""Resource-bounded PDF worker, not a filesystem/network sandbox."""
import sys,json,base64
from pathlib import Path
from parser_worker_v098 import apply_limits
def main():
    apply_limits()
    from worker_network_rc2 import deny_network
    deny_network()
    sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"infrastructure/production_candidate/system"))
    from server_system import source
    from pdf_engine import open_pdf,page_png,ocr_png
    from fastapi import HTTPException
    from io import BytesIO
    from pypdf import PdfReader
    request=json.loads(sys.argv[1]);data=sys.stdin.buffer.read(16*1024*1024+1)
    try:
        with open_pdf(data) as doc:
            op=request["op"]
            if op=="info":result={"pages":len(doc)}
            elif op=="render":result={"png":base64.b64encode(page_png(doc,request["page"])).decode("ascii")}
            elif op=="ocr":result=ocr_png(page_png(doc,request["page"],2),request["language"])
            elif op=="recognize":
                native=PdfReader(BytesIO(data))
                if native.is_encrypted or len(native.pages)>20 or len(native.pages)!=len(doc):raise HTTPException(422,"OCR page limit or invalid PDF")
                records=[]
                for i,page in enumerate(native.pages):
                    text=page.extract_text() or ""
                    r={"state":"NATIVE","text":text} if text.strip() else ocr_png(page_png(doc,i,2),request["language"])
                    if len(r["text"])>100000:r={"state":"TRUNCATED","text":r["text"][:100000]}
                    records.append({"state":r["state"],"text":r["text"]})
                result={"records":records}
            else:raise HTTPException(400,"invalid PDF operation")
        print(json.dumps({"ok":True,"result":result},ensure_ascii=False))
    except HTTPException as exc:
        print(json.dumps({"ok":False,"status":exc.status_code,"detail":exc.detail}))
if __name__=="__main__":main()
