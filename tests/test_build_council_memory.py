import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_council_memory import (
    build_memory, extract_model_output, extract_followup, save_memory
)


class CouncilMemoryTests(unittest.TestCase):
    def test_extract_actual_synthesis_and_next_check(self):
        md = "# UNVERIFIED\n\n" + chr(96) * 3 + "text\n" \
            + "**Next Check:**\nReview the original EU regulation.\n" \
            + chr(96) * 3 + "\n\n## Metadata"
        syn = extract_model_output(md)
        self.assertIn("Review the original", syn)
        self.assertEqual(extract_followup(syn), "Review the original EU regulation.")

    def test_persistent_history_and_no_fake_incomplete_results(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            daily = root / "reports" / "daily"
            for day, topic, status in (
                ("2026-12-13", "sanctions-block-reject", "completed_unverified_model_debate"),
                ("2026-12-14", "identity-payment", "completed_unverified_model_debate"),
                ("2026-12-15", "fake-unfinished", "failed"),
            ):
                p = daily / day
                p.mkdir(parents=True)
                (p / "manifest.json").write_text(json.dumps({
                    "date": day, "status": status, "topic_id": topic,
                    "actual_inference_turns": 5, "github_run_id": "1234"
                }), encoding="utf-8")
                (p / "question.md").write_text("# Topic: " + topic +
                                               "\n\nWhat's the documented mechanism?\n", encoding="utf-8")
                (p / "qwen-synthesis.md").write_text(
                    "# model\n" + chr(96)*3 + "text\n" +
                    "**Next Question:**\nWhere is the actual source?\n" +
                    chr(96)*3, encoding="utf-8")
            built = save_memory(root)
            self.assertEqual(built["rounds_retained"], 2)
            self.assertEqual(built["updated_from_day_utc"], "2026-12-14")
            self.assertEqual([x["topic_id"] for x in built["rounds_newest_first"]],
                             ["identity-payment", "sanctions-block-reject"])
            self.assertEqual(built["rounds_newest_first"][0]["next_source_check_proposed_unverified"],
                             "Where is the actual source?")
            self.assertEqual(json.loads((root / "research/council/memory.json").read_text(
                encoding="utf-8")), build_memory(root))
            self.assertNotIn("fake-unfinished", json.dumps(built))

    def test_empty_repository_yields_explicit_zero_memory(self):
        with tempfile.TemporaryDirectory() as d:
            result = build_memory(Path(d))
            self.assertEqual(result["rounds_retained"], 0)
            self.assertEqual(result["rounds_newest_first"], [])
            self.assertIsNone(result["updated_from_day_utc"])


if __name__ == "__main__":
    unittest.main()
