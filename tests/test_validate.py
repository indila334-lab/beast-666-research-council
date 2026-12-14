import sys
import tempfile
import unittest
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from validate import check_claims

class ClaimsTest(unittest.TestCase):
    def test_seed(self):
        self.assertEqual(check_claims(),4)
    def test_missing_counterargument_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'claims.json';p.write_text(json.dumps([{'id':'X','claim':'X','kind':'verified','status':'supported','as_of':'2026-12-14','sources':['https://example.org'],'counterevidence_or_limits':''}]),encoding='utf8')
            with self.assertRaises(ValueError):check_claims(p)
    def test_supported_without_sources_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'claims.json';p.write_text(json.dumps([{'id':'X','claim':'X','kind':'verified','status':'supported','as_of':'2026-12-14','sources':[],'counterevidence_or_limits':'test'}]),encoding='utf8')
            with self.assertRaises(ValueError):check_claims(p)

if __name__=='__main__':unittest.main()
