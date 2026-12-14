#!/usr/bin/env python3
"""Build a durable, bounded, attributed index of completed public AI debates.

This is NOT a personal memory service and does NOT validate AI research claims.
Data is sourced solely from successful local-council reports in GitHub.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from run_local_council import ROOT

DAILY_PATH = "reports/daily"
MEMORY_PATH = "research/council/memory.json"
MAX_ROUNDS = 24
MAX_SYNTHESIS_CHARS = 1400
MAX_QUESTION_CHARS = 400
MAX_FOLLOWUP_CHARS = 400
VALID_DATE = re.compile(r"20\d\d-\d\d-\d\d\Z")
NEXT_LINE = re.compile(
    r"(?im)^\s*(?:\*{0,2})(?:NEXT QUESTION|NEXT CHECK|NEXT TEST|FURTHER CHECK|DECISIVE TEST)"
    r"(?:\*{0,2})\s*:\s*(.+)$"
)


def extract_model_output(md: str) -> str:
    """Get generated prose, not the header and metadata surrounding a report."""
    fence = chr(96) * 3
    match = re.search("(?s)" + re.escape(fence + "text\n") +
                      r"(.*?)\n" + re.escape(fence), md)
    return match.group(1).strip() if match else ""


def extract_followup(synthesis: str) -> str | None:
    match = NEXT_LINE.search(synthesis)
    if not match:
        return None
    line = match.group(1).strip()
    return line[:MAX_FOLLOWUP_CHARS] if line else None


def build_memory(repo_root: Path) -> dict:
    daily = repo_root / DAILY_PATH
    entries: list[dict] = []
    for day in sorted(daily.glob("20??-??-??"), reverse=True):
        if not day.is_dir() or not VALID_DATE.fullmatch(day.name):
            continue
        try:
            manifest = json.loads((day / "manifest.json").read_text(encoding="utf-8"))
            if (manifest.get("status") != "completed_unverified_model_debate"
                    or manifest.get("date") != day.name
                    or manifest.get("actual_inference_turns") != 5):
                continue
            topic = manifest["topic_id"]
            if not isinstance(topic, str) or not re.fullmatch(r"[a-z0-9-]{4,48}", topic):
                continue
            question_md = (day / "question.md").read_text(encoding="utf-8")
            synthesis_md = (day / "qwen-synthesis.md").read_text(encoding="utf-8")
            synthesis = extract_model_output(synthesis_md)
            if not synthesis:
                continue
            question = re.sub(r"(?m)^\s*#.*\n", "", question_md).strip()[:MAX_QUESTION_CHARS]
            if not question:
                continue
            entries.append({
                "date": day.name,
                "topic_id": topic,
                "question": question,
                "model_generated_synthesis_unverified": synthesis[:MAX_SYNTHESIS_CHARS],
                "next_source_check_proposed_unverified": extract_followup(synthesis),
                "models": ["Qwen2.5-1.5B", "SmolLM2-1.7B"],
                "source": f"https://github.com/indila334-lab/beast-666-research-council/tree/main/{DAILY_PATH}/{day.name}",
                "last_run_id": str(manifest.get("github_run_id") or ""),
            })
            if len(entries) >= MAX_ROUNDS:
                break
        except (OSError, KeyError, ValueError, UnicodeError):
            continue

    return {
        "schema_version": 1,
        "type": "durable_public_council_index",
        "scope": "Completed local-agent debate records only; no personal XiaoZhi chat history, no automatic Grok or ChatGPT PR import",
        "evidence_status": "UNVERIFIED AI-generated interpretations; read original records and primary sources before relying on claims",
        "updated_from_day_utc": entries[0]["date"] if entries else None,
        "rounds_retained": len(entries),
        "rounds_newest_first": entries,
        "future_work": "Read the last unresolved check and new agent contributions; preserve dissent and annotate verified sources separately",
    }


def save_memory(repo_root: Path) -> dict:
    data = build_memory(repo_root)
    path = repo_root / MEMORY_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Validate snapshot equals actual completed reports")
    args = parser.parse_args()
    generated = build_memory(args.root)
    destination = args.root / MEMORY_PATH
    if args.check:
        try:
            stored = json.loads(destination.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise SystemExit("COUNCIL_MEMORY_CHECK=missing_or_corrupt")
        if stored != generated:
            raise SystemExit("COUNCIL_MEMORY_CHECK=stale")
        print("COUNCIL_MEMORY_CHECK=PASS")
    else:
        save_memory(args.root)
        print(f"COUNCIL_MEMORY_SAVED={generated['rounds_retained']}")


if __name__ == "__main__":
    main()
