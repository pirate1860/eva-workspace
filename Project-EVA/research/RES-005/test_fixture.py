import unittest,importlib.util
from pathlib import Path
from html.parser import HTMLParser
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("reference",HERE/"fixtures/reference.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Fixture(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(m.rank("alpha beta",[{"id":"b","text":"alpha"},{"id":"a","text":"alpha beta"}]),[("a",2),("b",1)])
    def test_tie(self):
        self.assertEqual(m.rank("none",[{"id":"b","text":"alpha"},{"id":"a","text":"beta"}]),[("a",0),("b",0)])
    def test_visible_structure(self):
        class P(HTMLParser):
            def __init__(self):super().__init__();self.ids=[]
            def handle_starttag(self,tag,attrs):self.ids += [v for k,v in attrs if k=="id"]
        parser=P();parser.feed((HERE/"fixtures/reference.html").read_text())
        self.assertEqual(parser.ids,["list","body"])
