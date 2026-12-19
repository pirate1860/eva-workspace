import sys,unittest,io,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"apps/eva-server/integration"))
from parser_process_v098 import extract_process
from windows_paths_v098 import component_issues,collision_key
class Parser(unittest.TestCase):
    def test_chinese(self):
        self.assertEqual(extract_process("知识管理".encode(),"a.txt")["text"],"知识管理")
    def test_invalid_name(self):
        with self.assertRaises(ValueError):extract_process(b"hello","bad"+chr(0)+".txt")
    def test_bad_pdf(self):
        self.assertEqual(extract_process(b"%PDF-1.7\\ninvalid","bad.pdf")["state"],"FAILED")
    def test_large_input(self):
        self.assertEqual(extract_process(b"a"*(16*1024*1024+1),"a.txt")["state"],"TOO_LARGE")
    def test_timeout(self):
        self.assertEqual(extract_process(b"hello","a.txt",timeout=0.001)["state"],"FAILED")
    def test_html(self):
        r=extract_process(b"<p>Hello</p><script>hidden</script>","a.html")
        self.assertEqual(r["state"],"READY");self.assertNotIn("hidden",r["text"])
    def test_xml_entity_rejected(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,"w") as z:z.writestr("word/document.xml",'<!DOCTYPE x [<!ENTITY e "bad">]><x>&e;</x>')
        self.assertEqual(extract_process(b.getvalue(),"a.docx")["state"],"FAILED")
    def test_output_bound(self):
        r=extract_process(b"a"*600000,"a.txt");self.assertEqual(r["state"],"TRUNCATED");self.assertEqual(len(r["text"]),500000)
class WindowsNames(unittest.TestCase):
    def test_devices(self):
        for n in ("CON","nul.txt","COM1.md","LPT²","AUX .txt"):
            self.assertIn("reserved_device",component_issues(n))
    def test_invalid(self):
        for n in ("a?b","a:b","a\\\\b","a.","a ","..","😀"*128):
            self.assertTrue(component_issues(n),n)
    def test_unicode(self):
        self.assertEqual(component_issues("研究资料😀.pdf"),[])
        self.assertEqual(collision_key("É.TXT"),collision_key("e\u0301.txt"))

if __name__=="__main__":unittest.main()
