import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from run_local_council import build_prompt, safe_round_id, write_report

class LocalCouncilTests(unittest.TestCase):
    def test_round_identifiers(self):
        self.assertEqual(safe_round_id("round-001"),"round-001")
        for value in ("../etc","round-","round-01/../bad","round-A"):
            with self.assertRaises(ValueError): safe_round_id(value)
    def test_roles_are_independent(self):
        claims=[{"id":"C-001","claim":"Example","status":"open","sources":[],
                 "counterevidence_or_limits":"Not proven"}]
        a=build_prompt("Check the claim",claims,"Analyst")
        b=build_prompt("Check the claim",claims,"Skeptic")
        self.assertNotEqual(a,b)
        self.assertIn("have NOT fetched",a)
        self.assertNotIn("Skeptic",a)
    def test_report_label_and_inert_content(self):
        with tempfile.TemporaryDirectory() as d:
            p=write_report(Path(d),"qwen","prompt","```shell\nrm -rf /\n```",{"actual_inference": True})
            data=p.read_text()
            self.assertIn("UNVERIFIED AI OUTPUT",data)
            self.assertIn("` ` `shell",data)
            self.assertIn("not verified research",data)
    def test_empty_answers_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):write_report(Path(d),"qwen","a","",{})

if __name__=="__main__":unittest.main()
