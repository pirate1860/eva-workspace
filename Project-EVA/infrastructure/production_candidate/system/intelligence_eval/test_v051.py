import unittest,json
from pathlib import Path
from evaluate_v051 import evaluate,rank3
class Evaluation(unittest.TestCase):
    def test_reproducible(self):
        expected=json.loads((Path(__file__).parent/"RESULTS_V051.json").read_text())
        self.assertEqual(evaluate(),expected)
    def test_short_corrob(self):
        r={"a":{"body":"clinical trial","title":"clinical trial","tags":["trial"]},"b":{"body":"clinical trial","title":"clinical trial","tags":["trial"]}}
        x=rank3(r,"a",{"g":{"b"}})
        self.assertEqual(x["related"][0]["id"],"b")
        self.assertEqual(x["classifications"][0]["support"],1)
    def test_empty(self):
        self.assertFalse(rank3({"a":{"body":"","title":"test","tags":[]}},"a",{})["source_ready"])
    def test_excluded_group(self):
        r={k:{"body":"network protocol packet routing latency congestion","title":"network","tags":["network"]} for k in ("a","b")}
        self.assertEqual(rank3(r,"a",{"g":{"a","b"}},excluded=["g"])["classifications"],[])
