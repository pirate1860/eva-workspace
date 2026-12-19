import unittest,tempfile
from pathlib import Path
from review_release_evidence import validate,digest,CASES
class Review(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name);self.f=self.p/"log.txt";self.f.write_text("synthetic evidence")
        self.sha="a"*64
        self.r={"case_id":"PG-01-empty-migration","gate":"postgres_live","result":"PASS","operator":"synthetic","environment":"fixture","procedure":"fixture procedure","observed":"fixture result","executed_at":"2026-12-15T00:00:00+00:00","artifacts":[{"path":"log.txt","sha256":digest(self.f)}]}
    def tearDown(self):self.tmp.cleanup()
    def check(self,records):return validate(self.p,{"format":1,"candidate_manifest_sha256":self.sha,"records":records},self.sha)
    def test_missing(self):self.assertEqual(self.check([])["gates"]["postgres_live"]["status"],"OPEN")
    def test_complete_still_blocked(self):
        records=[{**self.r,"case_id":k,"gate":g} for g,ids in CASES.items() for k in ids]
        r=self.check(records);self.assertTrue(r["structural_valid"]);self.assertEqual(r["release"],"BLOCKED");self.assertTrue(all(x["status"]=="REVIEW_REQUIRED" for x in r["gates"].values()))
    def test_tamper(self):
        self.f.write_text("changed");self.assertFalse(self.check([self.r])["structural_valid"])
    def test_duplicate(self):self.assertFalse(self.check([self.r,self.r])["structural_valid"])
    def test_traversal(self):
        self.r["artifacts"][0]["path"]="../log.txt";self.assertFalse(self.check([self.r])["structural_valid"])
    def test_candidate_mismatch(self):
        with self.assertRaises(ValueError):validate(self.p,{"format":1,"candidate_manifest_sha256":"b"*64,"records":[]},self.sha)
    def test_failed_case(self):
        self.r["result"]="FAIL";self.assertEqual(self.check([self.r])["gates"]["postgres_live"]["status"],"OPEN")
    def test_missing_timestamp_offset(self):
        self.r["executed_at"]="2026-12-15T00:00:00";self.assertFalse(self.check([self.r])["structural_valid"])
