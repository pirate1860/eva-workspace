import unittest,tempfile,json,hashlib
from pathlib import Path
from unittest.mock import patch
from release_preflight import verify_package,report,GATES
class Preflight(unittest.TestCase):
    def test_hash_and_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);f=p/"source.py";f.write_bytes(b"abc")
            (p/"FILE_MANIFEST.json").write_text(json.dumps({"source.py":hashlib.sha256(b"abc").hexdigest()}))
            self.assertTrue(verify_package(p));f.write_bytes(b"changed");self.assertFalse(verify_package(p))
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);(p/"FILE_MANIFEST.json").write_text(json.dumps({"../secret":"x"}))
            self.assertFalse(verify_package(p))
    def test_missing_manifest(self):
        with tempfile.TemporaryDirectory() as td:self.assertFalse(verify_package(Path(td)))
    def test_secrets_not_disclosed(self):
        r=report(env={"EVA_PG_URL":"secret-password","EVA_S3_ENDPOINT":"secret-endpoint"})
        self.assertNotIn("secret-password",json.dumps(r));self.assertNotIn("secret-endpoint",json.dumps(r))
    def test_release_fail_closed(self):
        with patch("release_preflight.inspect_environment",return_value={"packages":{k:"1" for k in __import__("release_preflight").PACKAGES},"manifest_matches":True}):
            r=report();self.assertEqual(r["release"]["status"],"BLOCKED")
            self.assertEqual(set(r["release"]["gates"]),set(GATES))
