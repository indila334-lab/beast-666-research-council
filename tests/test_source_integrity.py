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


class ReviewTests(unittest.TestCase):
    def setUp(self):
        import daily_council
        from unittest.mock import Mock
        self.d = daily_council
        self.llm = Mock()
        self.topic = {"question": "What is mandatory?", "focus": ["mandatory"]}
        self.items = [{"status": "unavailable"}, {
            "status": "retrieved_unreviewed", "url": "https://openid.net/",
            "chunks": ["a" * 200 + "mandatory provision", "another detail", "last passage"]}]

    def review(self, key, *answers):
        self.llm.create_chat_completion.side_effect = [
            {"choices": [{"message": {"content": s}}]} for s in answers]
        self.d.review_sources(self.llm, key, self.topic, self.items)
        return self.d.source_cards(self.items, key, self.topic["focus"])

    def test_blind_order_and_exact_selection(self):
        first = self.review("qwen", "2", "0", "1")
        self.assertIn("[S2:C1] mandatory provision", first)
        self.assertIn("[S2:C3] last passage", first)
        self.assertEqual(self.items[1]["chunk_review_status"], "partial")
        second = self.review("smol", "0", "1", "0")
        self.assertNotIn("mandatory provision", second)
        self.assertIn("[S2:C2] another detail", second)
        self.assertEqual(self.items[1]["chunk_review_status"], "reviewed_unverified")
        calls = self.llm.create_chat_completion.call_args_list
        self.assertEqual(len(calls), 6)
        for i, call in enumerate(calls):
            self.assertIn(self.items[1]["chunks"][i % 3][:20], call.kwargs["messages"][1]["content"])

    def test_invalid_selection_and_citations(self):
        cards = self.review("smol", "9", "invented", "1")
        self.assertEqual(self.items[1]["chunk_review_status"], "invalid_selections")
        answer, bad = self.d.check_citations("[S2:C3] [S2:C1] [S1] [S3:C4]", cards)
        self.assertEqual(bad, ["[S2:C1]", "[S1]", "[S3:C4]"])
        self.assertEqual(answer.count("[NOT VERIFIED]"), 3)
        self.assertIn("[S2:C3]", answer)

    def test_empty_review_aborts(self):
        with self.assertRaises(ValueError):
            self.review("smol", "1", "")
        self.assertNotIn("reviews", self.items[1])

    def test_prompt_reserves_all_three_sources(self):
        source = self.items[1]
        source["chunks"] = ["x"*200, "y"*200, "mandatory"]
        self.items = [dict(source) for _ in range(3)]
        self.review("qwen", *(["1"] * 9))
        prompt = self.d.stage_prompt(self.topic, self.items, "role", "synthesis",
                                     "a"*2000, "b"*2000, "c"*500)
        self.assertLessEqual(len(prompt), self.d.MAX_INPUT_CHARS)
        for i in range(1, 4):
            self.assertIn(f"[S{i}:C3] mandatory", prompt)
            self.assertEqual(len(self.items[i-1]["reviews"]["qwen"]), 3)

    def test_unrelated_synthesis_is_excluded(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            day = Path(tmp) / "2026-12-16"
            day.mkdir()
            (day / "manifest.json").write_text(json.dumps({
                "topic_id": "sanctions", "status": "completed_unverified_model_debate"}))
            (day / "qwen-synthesis.md").write_text("```text\nOFAC\n```")
            self.assertEqual(self.d.previous_continuity(Path(tmp), "age-verification"), "")
            self.assertEqual(self.d.previous_continuity(Path(tmp), "sanctions"), "OFAC")

    def test_round_manifest_and_source_mapping(self):
        import json
        import tempfile
        from io import BytesIO, StringIO
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        url = "https://openid.net/specs/example"
        topic = dict(self.topic, id="example", sources=[url],
                     question="Which requirements are mandatory?")
        raw = b"mandatory " * 200
        page = BytesIO(raw)
        page.headers = {"Content-Type": "text/plain"}
        page.geturl = lambda: url
        prompts = []

        def generate(messages, **options):
            prompts.append(messages[-1]["content"])
            value = "1" if "grammar" in options else "Evidence [S1:C1] [S2:C1]"
            return {"choices": [{"message": {"content": value}}]}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agenda = root / "research/council/agenda.json"
            agenda.parent.mkdir(parents=True)
            agenda.write_text(json.dumps({"schema_version": 1, "topics": [topic]}))
            llm = Mock(create_chat_completion=generate)
            modules = {
                "llama_cpp": SimpleNamespace(Llama=Mock(return_value=llm), LlamaGrammar=Mock()),
                "huggingface_hub": SimpleNamespace(hf_hub_download=Mock(return_value=agenda)),
            }
            with patch.dict(sys.modules, modules), patch.object(self.d, "ROOT", root), \
                    patch.object(self.d, "urlopen", return_value=page), \
                    patch.object(sys, "argv", ["daily", "--date", "2026-12-18"]), \
                    patch.object(sys, "stdout", StringIO()):
                self.d.main()
                self.d.main()
            day = root / "reports/daily/2026-12-18"
            manifest = json.loads((day / "manifest.json").read_text())
            self.assertEqual(len(prompts), 9)
            self.assertEqual(manifest["actual_inference_turns"], 5)
            self.assertEqual(manifest["chunk_review_calls"], 4)
            self.assertEqual(manifest["total_inference_calls"], 9)
            self.assertEqual(manifest["rejected_citations"]["qwen-synthesis"], ["[S2:C1]"])
            item, = json.loads((day / "sources.json").read_text())
            self.assertEqual(item["final_url"], url)
            self.assertEqual(item["chunk_review_status"], "reviewed_unverified")
            self.assertEqual(item["reviews"]["smol"][1]["quote"], item["chunks"][1][:200])
            self.assertNotIn("Evidence [S1:C1]", prompts[5])
            self.assertIn("[NOT VERIFIED]", (day / "qwen-synthesis.md").read_text())

    def test_evidence_label_is_not_a_citation(self):
        for text in ("EVIDENCE: unsupported", "EVIDENCE: unsupported [S2:C99]"):
            cleaned, _ = self.d.check_citations(text, "[S2:C1] a passage")
            self.assertTrue(cleaned.startswith("[NOT VERIFIED] No valid chunk citation."))

    def test_synthesis_can_use_other_reviewers_evidence(self):
        self.review("qwen", "0", "0", "0")
        self.review("smol", "0", "1", "1")
        opening = self.d.stage_prompt(self.topic, self.items, "role", "opening")
        self.assertNotIn("another detail", opening)
        for stage in ("reply", "synthesis"):
            prompt = self.d.stage_prompt(self.topic, self.items, "role", stage)
            self.assertIn("[S2:C2] another detail", prompt)
        self.review("qwen", "2", "0", "1")
        joint = self.d.source_cards(self.items, "joint", self.topic["focus"])
        self.assertIn("[S2:C1]", joint)
        self.assertIn("[S2:C2]", joint)
