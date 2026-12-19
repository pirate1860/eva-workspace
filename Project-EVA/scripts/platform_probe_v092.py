"""Read-only platform facts; no compatibility approval."""
import json,platform,shutil,sys,os
from pathlib import Path
def probe():
    machine=platform.machine().lower();system=platform.system()
    release={}
    if system=="Linux":
        try:release=platform.freedesktop_os_release()
        except OSError:pass
    return {"system":system,"machine":machine,"python":platform.python_version(),
            "os_id":release.get("ID"),"os_version":release.get("VERSION_ID"),
            "windows_x86_64_observed":system=="Windows" and machine in ("amd64","x86_64"),
            "kylin_arm64_observed":system=="Linux" and machine in ("aarch64","arm64") and release.get("ID","").lower()=="kylin",
            "commands":{k:bool(shutil.which(k)) for k in ("node","npm","tsc","tesseract")},
            "release":"BLOCKED","note":"OS facts are not workflow evidence; browser/device must be independently observed."}
if __name__=="__main__":print(json.dumps(probe(),indent=2))
