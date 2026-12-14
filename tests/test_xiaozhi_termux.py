import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "integrations" / "xiaozhi"
sys.path.insert(0, str(SOURCE))
spec = importlib.util.spec_from_file_location("xiaozhi_termux", SOURCE / "termux_mcp_server.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class TermuxReadOnlyMCPTests(unittest.TestCase):
    def test_initialization(self):
        r = m.dispatch({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                        "params": {"protocolVersion": "2025-03-26"}})
        self.assertEqual(r["result"]["protocolVersion"], "2025-03-26")
        self.assertIn("tools", r["result"]["capabilities"])

    def test_three_read_tools_discoverable(self):
        r = m.dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(set(x["name"] for x in r["result"]["tools"]),
                         {"get_latest_council_debate", "get_research_agenda", "get_council_memory"})
        self.assertEqual(m.dispatch({"jsonrpc": "2.0", "method": "notifications/initialized"}), None)

    def test_tool_call_returns_a_real_structured_reply(self):
        expected = {"status": "ok", "day_utc": "2026-12-14",
                    "unverified_model_synthesis": "This is not verified."}
        with patch.dict(m.FUNCS, {"get_latest_council_debate": lambda: expected}):
            r = m.dispatch({"jsonrpc": "2.0", "id": 3,
                            "method": "tools/call",
                            "params": {"name": "get_latest_council_debate", "arguments": {}}})
        self.assertFalse(r["result"]["isError"])
        self.assertIn("unverified_model_synthesis", r["result"]["content"][0]["text"])

    def test_council_memory_is_retrieved_as_data(self):
        expected = {"status": "ok", "snapshot_latest_day": "2026-12-14",
                    "recent_debates": [{"topic": "identity-payment"}]}
        with patch.dict(m.FUNCS, {"get_council_memory": lambda: expected}):
            r = m.dispatch({"jsonrpc": "2.0", "id": 8, "method": "tools/call",
                            "params": {"name": "get_council_memory", "arguments": {}}})
        self.assertFalse(r["result"]["isError"])
        self.assertIn("identity-payment", r["result"]["content"][0]["text"])

    def test_no_write_tool_and_reject_unexpected_arguments(self):
        r = m.dispatch({"jsonrpc": "2.0", "id": 4,
                        "method": "tools/call", "params": {"name": "create_issue"}})
        self.assertEqual(r["error"]["code"], -32602)
        r2 = m.dispatch({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                         "params": {"name": "get_research_agenda", "arguments": {"secret": "x"}}})
        self.assertEqual(r2["error"]["code"], -32602)

    def test_endpoint_pattern_accepts_current_token_name_only(self):
        script = (SOURCE / "start-termux.sh").read_text(encoding="utf-8")
        self.assertIn("wss://api.xiaozhi.me/mcp/\\?token=*)", script)
        self.assertNotIn("wss://api.xiaozhi.me/mcp/\\?t=*)", script)

    def test_shell_script_private_input(self):
        script = (SOURCE / "start-termux.sh").read_text(encoding="utf-8")
        self.assertIn("read -r -s MCP_ENDPOINT", script)
        self.assertNotIn("echo $MCP_ENDPOINT", script)
        self.assertNotIn("export MCP_ENDPOINT='wss:", script)
        self.assertIn("c537f71d61fd73b47d6c8955b5df6d3721acf4e4", script)


if __name__ == "__main__":
    unittest.main()
