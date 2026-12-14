#!/usr/bin/env python3
"""Read-only public GitHub research tools for the XiaoZhi MCP bridge.

Runs *outside* ESP32 firmware, via the pinned official XiaoZhi MCP pipe.
No GitHub credentials and no XiaoZhi endpoint are hardcoded or logged.
"""
from __future__ import annotations

import json
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

OWNER = "indila334-lab"
REPO = "beast-666-research-council"
API = f"https://api.github.com/repos/{OWNER}/{REPO}/contents"
RAW = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/main"
MAX_BYTES = 38000
MAX_OUTPUT = 2200
DATE = re.compile(r"20\d{2}-\d{2}-\d{2}\Z")


def _fetch(url: str) -> bytes:
    parsed = urlsplit(url)
    allowed = (url.startswith(API + "/") and parsed.hostname == "api.github.com") or (
        url.startswith(RAW + "/") and parsed.hostname == "raw.githubusercontent.com")
    if parsed.scheme != "https" or not allowed or parsed.username or parsed.password or parsed.port:
        raise ValueError("URL outside fixed public GitHub read-only scope")
    request = Request(url, headers={"Accept": "application/vnd.github+json",
                                    "User-Agent": "beast-666-research-council-xiaozhi-readonly/1"})
    with urlopen(request, timeout=12) as res:
        final = urlsplit(res.geturl())
        if final.scheme != "https" or final.hostname not in ("api.github.com", "raw.githubusercontent.com"):
            raise ValueError("unexpected redirect host")
        data = res.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("oversized GitHub response")
        return data


def _text_from_markdown(markdown: str, limit: int = MAX_OUTPUT) -> str:
    """Extract a short answer; keep output explicitly labeled unverified."""
    markdown = re.sub(r"\x60{3}[^\n]*\n", "", markdown)
    markdown = markdown.replace("\x60\x60\x60", "")
    markdown = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", markdown)
    markdown = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", markdown)
    markdown = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", markdown)
    markdown = re.sub(r"\s+", " ", markdown).strip()
    if not markdown:
        return "Текст отчёта пуст."
    return markdown[:limit]


def _dates_from_listing(data: bytes) -> list[str]:
    listing = json.loads(data)
    if not isinstance(listing, list):
        raise ValueError("GitHub daily report listing is not a directory")
    dates = [entry["name"] for entry in listing
             if isinstance(entry, dict) and entry.get("type") == "dir"
             and isinstance(entry.get("name"), str) and DATE.fullmatch(entry["name"])]
    return sorted(dates, reverse=True)


def get_latest_council_debate() -> dict:
    """What did the public AI research council last debate? Read-only source."""
    try:
        listing = _dates_from_listing(_fetch(f"{API}/reports/daily?ref=main"))
        if not listing:
            return {"status": "no_reports", "message": "Ежедневные отчёты пока отсутствуют."}
        day = listing[0]
        index = _fetch(f"{RAW}/reports/daily/{day}/INDEX.md").decode("utf-8", "replace")
        synthesis = _fetch(f"{RAW}/reports/daily/{day}/qwen-synthesis.md").decode("utf-8", "replace")
        return {
            "status": "ok",
            "day_utc": day,
            "question_and_structure": _text_from_markdown(index, 1000),
            "unverified_model_synthesis": _text_from_markdown(synthesis, 1300),
            "caution": "Это непроверенные выводы ИИ, не установленный факт.",
            "source": f"https://github.com/{OWNER}/{REPO}/tree/main/reports/daily/{day}",
        }
    except (OSError, ValueError, TimeoutError, json.JSONDecodeError) as exc:
        return {"status": "unavailable", "message": "Сейчас нельзя прочитать отчёты GitHub.",
                "error_type": type(exc).__name__}


def get_research_agenda() -> dict:
    """List current topics already approved for the public research council."""
    try:
        agenda = json.loads(_fetch(f"{RAW}/research/council/agenda.json"))
        topics = agenda.get("topics", [])
        return {
            "status": "ok",
            "planned_topics": [{"id": t.get("id"), "question": str(t.get("question", ""))[:220]}
                               for t in topics[:12] if isinstance(t, dict)],
            "notice": "Это программа исследований, а не подтверждённые результаты.",
        }
    except (OSError, ValueError, TimeoutError, json.JSONDecodeError) as exc:
        return {"status": "unavailable", "message": "Программа исследований недоступна.",
                "error_type": type(exc).__name__}


def get_council_memory() -> dict:
    """Get durable research continuity across XiaoZhi voice sessions.

    Read-only memory contains attributed archived AI debates. It does NOT
    record personal voice messages, and cannot remember an argument that
    was never saved to the public GitHub repository.
    """
    try:
        index = json.loads(_fetch(f"{RAW}/research/council/memory.json"))
        if index.get("schema_version") != 1 or index.get("type") != "durable_public_council_index":
            raise ValueError("unexpected memory version")
        rounds = index.get("rounds_newest_first")
        if not isinstance(rounds, list) or len(rounds) > 24:
            raise ValueError("invalid memory entries")
        recent = []
        for entry in rounds[:3]:
            if not isinstance(entry, dict):
                raise ValueError("invalid memory row")
            recent.append({
                "date": str(entry.get("date", ""))[:10],
                "topic": str(entry.get("topic_id", ""))[:48],
                "question": str(entry.get("question", ""))[:400],
                "previous_unverified_argument": str(
                    entry.get("model_generated_synthesis_unverified", ""))[:750],
                "unresolved_check": str(entry.get(
                    "next_source_check_proposed_unverified") or "")[:400],
                "source": str(entry.get("source", ""))[:220],
            })
        # Cross-agent summary is curated separately; it never replaces source reports.
        try:
            curated_md = _fetch(f"{RAW}/research/council/COUNCIL_MEMORY.md").decode(
                "utf-8", "replace")
            marker = "## Ключевая открытая дискуссия"
            curated = curated_md.split(marker, 1)[-1] if marker in curated_md else curated_md
            curated_context = _text_from_markdown(curated, 1250)
        except (OSError, ValueError, TimeoutError):
            curated_context = "Сводка межмодельных дискуссий пока недоступна."
        return {
            "cross_agent_research_context_unverified": curated_context,
            "status": "ok",
            "memory_source": "public_git_repo",
            "snapshot_latest_day": index.get("updated_from_day_utc"),
            "total_archived_rounds_in_index": index.get("rounds_retained"),
            "recent_debates": recent,
            "note": "Сохранённые в GitHub аргументы локальных ИИ, не доказанные факты. "
                    "Голосовые ответы кубика в эту память автоматически не записываются.",
        }
    except (OSError, ValueError, TimeoutError, json.JSONDecodeError, TypeError) as exc:
        return {"status": "unavailable",
                "message": "Сейчас нельзя прочитать долгосрочную исследовательскую память GitHub.",
                "error_type": type(exc).__name__}


if __name__ == "__main__":
    # Imported only when running the real MCP service. Unit tests require no MCP package.
    from mcp.server.fastmcp import FastMCP

    service = FastMCP("ResearchCouncilVoiceReadOnly")
    service.tool()(get_latest_council_debate)
    service.tool()(get_research_agenda)
    service.tool()(get_council_memory)
    service.run(transport="stdio")
