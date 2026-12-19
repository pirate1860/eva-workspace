import unittest,json
from unittest.mock import patch
from live_gate_v091 import readiness
class Gate(unittest.TestCase):
    def env(self):
        return {"EVA_PG_URL":"postgresql+psycopg://user:secret@db.example/eva_test_run?sslmode=verify-full","EVA_S3_ENDPOINT":"https://objects.example","EVA_S3_BUCKET":"eva-test","EVA_S3_PREFIX":"eva-candidate/test-run","EVA_CONFIRM_DISPOSABLE":"YES"}
    def test_missing(self):
        r=readiness({},False);self.assertEqual(r["status"],"BLOCKED");self.assertFalse(r["network_attempted"])
    def test_ready_not_approved(self):
        r=readiness(self.env(),True);self.assertEqual(r["status"],"READY_FOR_EXPLICIT_LIVE_ATTEMPT");self.assertEqual(r["release"],"BLOCKED");self.assertNotIn("secret",json.dumps(r))
    def test_tls(self):
        e=self.env();e["EVA_PG_URL"]=e["EVA_PG_URL"].replace("verify-full","disable");self.assertEqual(readiness(e,True)["status"],"BLOCKED")
    def test_candidate_not_test(self):
        e=self.env();e["EVA_PG_URL"]=e["EVA_PG_URL"].replace("eva_test_run","eva_candidate_run");self.assertEqual(readiness(e,True)["status"],"BLOCKED")
    def test_prefix(self):
        e=self.env();e["EVA_S3_PREFIX"]="eva-candidate/run";self.assertEqual(readiness(e,True)["status"],"BLOCKED")
    def test_insecure_s3(self):
        e=self.env();e["EVA_S3_ENDPOINT"]="http://objects.example";self.assertEqual(readiness(e,True)["status"],"BLOCKED")
    def test_confirmation(self):
        e=self.env();del e["EVA_CONFIRM_DISPOSABLE"];self.assertEqual(readiness(e,True)["status"],"BLOCKED")
    def test_harness_does_not_connect_when_blocked(self):
        import validate_live
        with patch.dict("os.environ",{},clear=True),patch("validate_live.engine_for") as connect:
            with self.assertRaises(RuntimeError):validate_live.main()
            connect.assert_not_called()
