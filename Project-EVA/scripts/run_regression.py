from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
suites=[root/"experiments/eva-lab"/x for x in ["object_model","persistence","transfer","security"]]+[root/"apps/eva-server/integration"]
for path in suites:
    print("\\n== "+str(path.relative_to(root))+" ==",flush=True)
    subprocess.run([sys.executable,"-B","-m","unittest","-v"],cwd=path,check=True)
