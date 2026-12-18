import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from daily_council import reject_error_page, source_chunks


class SourceIntegrityTests(unittest.TestCase):
    def test_soft_error_redirect(self):
        with self.assertRaises(ValueError):
            reject_error_page("https://digital-strategy.ec.europa.eu/en/page-not-found",
                              b"<html>Long error text</html>", "text/html")

    def test_soft_error_title(self):
        with self.assertRaises(ValueError):
            reject_error_page("https://openid.net/specs/example",
                              b"<title>Document not found</title>", "text/html")

    def test_valid_document(self):
        reject_error_page("https://openid.net/specs/example",
                          b"<title>Specification</title><p>Access denied is an error code.</p>", "text/html")

    def test_complete_chunk_coverage(self):
        original = "0123456789" * 1000
        chunks = source_chunks(original.encode(), "text/plain", 1800, 180)
        self.assertGreater(len(chunks), 2)
        self.assertEqual(chunks[0] + "".join(c[180:] for c in chunks[1:]), original)
        self.assertTrue(all(len(c) <= 1800 for c in chunks))

    def test_invalid_overlap(self):
        with self.assertRaises(ValueError):
            source_chunks(b"example", "text/plain", 10, 10)
