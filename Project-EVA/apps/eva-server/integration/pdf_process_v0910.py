"""Bounded PDF subprocess transport; not a security sandbox."""
import sys,os,signal,subprocess,tempfile,json,base64
from pathlib import Path
from fastapi import HTTPException
MAX_BYTES=16*1024*1024
MAX_OUTPUT=4*1024*1024
def call_pdf(data,op,timeout=30,**args):
    if sys.platform!="linux":raise HTTPException(503,"PDF process mode requires Linux")
    if len(data)>MAX_BYTES:raise HTTPException(413,"PDF input limit")
    if op not in ("info","render","ocr","recognize"):raise ValueError("invalid operation")
    if op in ("ocr","recognize") and args.get("language") not in ("eng","chi_sim","eng+chi_sim"):raise HTTPException(400,"unsupported language")
    worker=Path(__file__).with_name("pdf_worker_v0910.py")
    with tempfile.TemporaryDirectory(prefix="eva-pdf-") as td,tempfile.TemporaryFile() as output:
        env={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","PYTHONPATH","LD_LIBRARY_PATH") if k in os.environ}
        env.update(HOME=td,TMPDIR=td,PYTHONDONTWRITEBYTECODE="1",OMP_THREAD_LIMIT="1")
        with subprocess.Popen([sys.executable,"-B",str(worker),json.dumps({"op":op,**args})],stdin=subprocess.PIPE,stdout=output,stderr=subprocess.DEVNULL,cwd=td,env=env,start_new_session=True) as proc:
            try:proc.communicate(data,timeout=timeout)
            except subprocess.TimeoutExpired:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                proc.communicate()
                raise HTTPException(504,"PDF process timeout")
            if proc.returncode:raise HTTPException(422,"PDF process failed")
        output.seek(0)
        try:
            raw=output.read(MAX_OUTPUT+1)
            if len(raw)>MAX_OUTPUT:raise ValueError()
            envelope=json.loads(raw)
            if envelope["ok"] is False:
                if envelope["status"] not in (400,404,413,415,422,503,504):raise ValueError()
                raise HTTPException(envelope["status"],str(envelope["detail"])[:200])
            if envelope["ok"] is not True:raise ValueError()
            result=envelope["result"]
            if op=="info":
                if type(result["pages"]) is not int or not 0<=result["pages"]<=100:raise ValueError()
            elif op=="render":
                png=base64.b64decode(result["png"],validate=True)
                if not png.startswith(bytes.fromhex("89504e470d0a1a0a")):raise ValueError()
                return png
            elif op=="ocr":
                if result["language"]!=args["language"] or result["state"] not in ("READY","EMPTY","TRUNCATED") or not isinstance(result["text"],str) or len(result["text"])>100000:raise ValueError()
            else:
                rows=result["records"]
                if not isinstance(rows,list) or not 0<len(rows)<=20:raise ValueError()
                if any(r["state"] not in ("NATIVE","READY","EMPTY","TRUNCATED") or not isinstance(r["text"],str) or len(r["text"])>100000 for r in rows):raise ValueError()
            return result
        except (ValueError,TypeError,KeyError,AttributeError):raise HTTPException(422,"invalid PDF process response")
