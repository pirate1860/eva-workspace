import unittest,subprocess,sys,json
from pathlib import Path
APP=Path(__file__).resolve().parents[3]/"apps/eva-server/integration"
class NetworkBoundary(unittest.TestCase):
    def probe(self,code):
        r=subprocess.run([sys.executable,"-B","-c","import sys;sys.path.insert(0,"+repr(str(APP))+");from worker_network_rc2 import deny_network;deny_network();"+code],capture_output=True,text=True,timeout=15)
        self.assertEqual(r.returncode,0,r.stderr)
        return r.stdout.strip()
    def test_socket_denial(self):
        code="""import socket,errno
for family,kind in [(socket.AF_INET,socket.SOCK_STREAM),(socket.AF_INET,socket.SOCK_DGRAM),(socket.AF_UNIX,socket.SOCK_STREAM)]:
    try:socket.socket(family,kind)
    except OSError as e:assert e.errno==errno.EPERM
    else:raise AssertionError("socket allowed")
print("denied")
"""
        self.assertEqual(self.probe(code),"denied")
    def test_child_inherits(self):
        self.assertEqual(self.probe('import subprocess;print(subprocess.check_output([sys.executable,"-c","import socket,errno;\\ntry:socket.socket()\\nexcept OSError as e:assert e.errno==errno.EPERM;print(\'denied\')\\nelse:raise AssertionError()"],text=True).strip())'),"denied")
    def test_file_access_not_isolated(self):
        self.assertEqual(self.probe('import tempfile;f=tempfile.TemporaryFile();f.write(b"ok");f.seek(0);print(f.read().decode())'),"ok")
