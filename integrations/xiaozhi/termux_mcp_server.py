#!/usr/bin/env python3
"""Tiny stdio MCP 2025-03-26 adapter for read-only XiaoZhi tools.

Uses Python stdlib only. The official XiaoZhi websocket bridge forwards one
JSON-RPC message per line to this process. No write methods are exposed.
"""
from __future__ import annotations

import json
import sys

from voice_council import get_latest_council_debate, get_research_agenda, get_council_memory


TOOLS = [
    {
        "name": "get_latest_council_debate",
        "description": "Получить реальный последний отчёт исследовательского совета из публичного GitHub. Прочитай его перед обсуждением и называй выводы непроверенными.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_council_memory",
        "description": "Получить постоянную исследовательскую память GitHub: прежние споры, незакрытые вопросы, последние выводы. Используй при новой голосовой сессии, чтобы продолжить обсуждение.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_research_agenda",
        "description": "Получить список тем независимого исследовательского совета из публичного GitHub.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]
FUNCS = {
    "get_latest_council_debate": get_latest_council_debate,
    "get_research_agenda": get_research_agenda,
    "get_council_memory": get_council_memory,
}


def _result(id_value, result):
    return {"jsonrpc": "2.0", "id": id_value, "result": result}


def _error(id_value, code, message):
    return {"jsonrpc": "2.0", "id": id_value,
            "error": {"code": code, "message": message}}


def dispatch(message):
    """JSON-RPC requests only; notifications never produce output."""
    if not isinstance(message, dict):
        return _error(None, -32600, "Invalid Request")
    method = message.get("method")
    if "id" not in message:
        return None
    id_value = message["id"]
    params = message.get("params") or {}
    if not isinstance(params, dict):
        return _error(id_value, -32602, "Invalid params")
    if method == "initialize":
        requested = params.get("protocolVersion")
        supported = ("2024-11-05", "2025-03-26", "2025-06-18")
        protocol = requested if requested in supported else "2025-03-26"
        return _result(id_value, {
            "protocolVersion": protocol,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "XiaoZhiCouncilPublicReadOnly", "version": "0.1.0"},
            "instructions": "Tools read public GitHub reports. AI conclusions are UNVERIFIED.",
        })
    if method == "ping":
        return _result(id_value, {})
    if method == "tools/list":
        return _result(id_value, {"tools": TOOLS})
    if method == "tools/call":
        name = params.get("name")
        fn = FUNCS.get(name)
        if fn is None:
            return _error(id_value, -32602, "Unknown research tool")
        args = params.get("arguments") or {}
        if not isinstance(args, dict) or args:
            return _error(id_value, -32602, "This read-only tool takes no arguments")
        try:
            answer = fn()
            text = json.dumps(answer, ensure_ascii=False)
            return _result(id_value, {
                "content": [{"type": "text", "text": text}],
                "isError": answer.get("status") not in ("ok", "no_reports"),
            })
        except Exception as exc:
            # Never include secrets, raw URLs or stack traces in returned errors.
            return _result(id_value, {
                "content": [{"type": "text",
                             "text": "Public research source temporarily unavailable (" +
                                     type(exc).__name__ + ")."}],
                "isError": True,
            })
    if method in ("resources/list", "prompts/list"):
        return _result(id_value, {"resources" if method == "resources/list" else "prompts": []})
    return _error(id_value, -32601, "Method not found")


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
            reply = dispatch(msg)
        except (json.JSONDecodeError, UnicodeError):
            reply = _error(None, -32700, "Parse error")
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False, separators=(",", ":")) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
