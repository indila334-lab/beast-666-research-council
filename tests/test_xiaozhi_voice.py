import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[1] / "integrations" / "xiaozhi" / "voice_council.py"
spec = importlib.util.spec_from_file_location("voice_council", SRC)
voice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voice)


class XiaoZhiVoiceTests(unittest.TestCase):
    def test_extract_from_daily_directory(self):
        raw = json.dumps([
            {"name": "2026-12-13", "type": "dir"},
            {"name": "2026-12-14", "type": "dir"},
            {"name": "2026-99-99", "type": "file"},
            {"name": "../test", "type": "dir"}
        ]).encode()
        self.assertEqual(voice._dates_from_listing(raw), ["2026-12-14", "2026-12-13"])

    def test_response_is_readonly_and_unverified(self):
        def fake_fetch(url):
            if "/reports/daily?ref=main" in url:
                return json.dumps([{"name": "2026-12-14", "type": "dir"}]).encode()
            if "INDEX.md" in url:
                return b"# Round topic\nQuestion of the day"
            if "qwen-synthesis.md" in url:
                return b"# Unverified result\nAnother model does not agree."
            raise AssertionError("Unexpected external address")
        with patch.object(voice, "_fetch", side_effect=fake_fetch):
            result = voice.get_latest_council_debate()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["day_utc"], "2026-12-14")
        self.assertIn("непроверенные", result["caution"].lower())
        self.assertIn("Another model", result["unverified_model_synthesis"])

    def test_durable_memory_survives_new_sessions(self):
        snapshot = {
            "schema_version": 1,
            "type": "durable_public_council_index",
            "updated_from_day_utc": "2026-12-14",
            "rounds_retained": 1,
            "rounds_newest_first": [{
                "date": "2026-12-14", "topic_id": "identity-payment",
                "question": "What is the evidence?",
                "model_generated_synthesis_unverified": "Test a specific primary source.",
                "next_source_check_proposed_unverified": "Read the primary regulation.",
                "source": "https://github.com/example/archive"
            }]
        }
        def fake_fetch(url):
            if url.endswith("/research/council/memory.json"):
                return json.dumps(snapshot).encode()
            if url.endswith("/research/council/COUNCIL_MEMORY.md"):
                return "## Ключевая открытая дискуссия\nGrok and Cube disagreed with a claim.\n".encode()
            raise AssertionError("Unexpected URL")
        with patch.object(voice, "_fetch", side_effect=fake_fetch):
            first = voice.get_council_memory()
            second = voice.get_council_memory()
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "ok")
        self.assertEqual(first["recent_debates"][0]["topic"], "identity-payment")
        self.assertIn("Grok and Cube", first["cross_agent_research_context_unverified"])
        self.assertIn("автоматически не записываются", first["note"])

    def test_bad_json_is_handled_without_claim_of_success(self):
        with patch.object(voice, "_fetch", return_value=b"not json"):
            result = voice.get_latest_council_debate()
        self.assertEqual(result["status"], "unavailable")

    def test_markdown_is_inert_and_short(self):
        cleaned = voice._text_from_markdown("# Heading\n[link](https://example.com)\n" + "z" * 5000)
        self.assertLessEqual(len(cleaned), 2200)
        self.assertIn("link", cleaned)
        self.assertNotIn("https://example.com", cleaned)

    def test_no_secret_endpoint_or_write_methods(self):
        source = SRC.read_text(encoding="utf-8")
        self.assertNotIn("MCP_ENDPOINT =", source)
        self.assertNotIn("Authorization: Bearer", source)
        self.assertNotIn("create_issue", source)
        self.assertNotIn("push_files", source)


if __name__ == "__main__":
    unittest.main()
