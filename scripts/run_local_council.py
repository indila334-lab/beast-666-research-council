#!/usr/bin/env python3
"""Real CPU-only inference by two independent, open-weight LLMs. No user API keys."""
from __future__ import annotations
import argparse
import gc
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = {
    "qwen": {
        "repo": "Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        "filename": "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "revision": "dd26da440ef0330c47919d1ecae0966d24022222",
        "label": "Qwen2.5-1.5B-Instruct",
        "role": "Independent technical analyst. Look for actual mechanisms, limits and alternative causes.",
    },
    "smol": {
        "repo": "bartowski/SmolLM2-1.7B-Instruct-GGUF",
        "filename": "SmolLM2-1.7B-Instruct-Q4_K_M.gguf",
        "revision": "ddde4293f6050e8b81cca2ea2438c2fe444a0d5b",
        "label": "SmolLM2-1.7B-Instruct",
        "role": "Independent skeptical reviewer. Prioritize strongest disconfirming evidence and uncertainty.",
    },
}

def safe_round_id(value: str) -> str:
    if not value.startswith("round-") or len(value) > 24 or not all(c.isdigit() or c == "-" for c in value[6:]):
        raise ValueError("invalid round identifier")
    if not any(c.isdigit() for c in value[6:]):
        raise ValueError("empty round identifier")
    return value

def build_prompt(question: str, claims: list[dict], role: str) -> str:
    if not question.strip() or len(question) > 6000:
        raise ValueError("question must contain 1-6000 characters")
    # Compact input: large research dossiers overwhelmed sub-2B models in round 1.
    narrow = [c for c in claims if c.get("id") in ("C-002", "C-004")]
    selected = " | ".join(
        (c["id"] + ": " + c["claim"][:150] + " LIMIT: " + c["counterevidence_or_limits"][:150])
        for c in narrow
    )
    return (
        "Independent research council. " + role + "\\n"
        "You have NOT fetched any external sources. Do not pretend otherwise. "
        "Do not repeat the question. Do not identify real people as Antichrist. "
        "Make no supernatural assertions as fact. "
        "Answer in FOUR concise lines: 1) VERDICT, 2) WHAT EXISTS, "
        "3) STRONGEST OBJECTION, 4) WHAT PRIMARY SOURCE TO CHECK NEXT.\\n"
        "Question: Does the existence of sanctions-based payment blocks by itself prove "
        "the universal economic restriction in Revelation 13 has been fulfilled?\\n"
        "Relevant starting context: " + selected + "\\n"
        "Your four lines: "
    )

def write_report(outdir: Path, key: str, prompt: str, answer: str, metadata: dict) -> Path:
    if key not in REGISTRY:
        raise ValueError("unknown model")
    if not answer.strip():
        raise ValueError("empty inference response")
    outdir.mkdir(parents=True, exist_ok=True)
    # Model text is displayed as inert text, never executed as commands.
    escaped = answer.strip().replace("```", "` ` `")
    path = outdir / f"{key}.md"
    head = f"# {REGISTRY[key]['label']} | UNVERIFIED AI OUTPUT\n\n"
    note = ("> Actual local model inference, **not verified research**. "
            "This is not evidence that any external source was opened or that any person was identified.\n\n")
    path.write_text(head + note + "```text\n" + escaped + "\n```\n\n"
        + "## Reproducibility\n```json\n" + json.dumps(metadata, indent=2, ensure_ascii=False) + "\n```\n",
        encoding="utf-8")
    return path

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--round", default="round-001")
    args = parser.parse_args()
    round_id = safe_round_id(args.round)
    question = (ROOT / "research" / "rounds" / round_id / "question.md").read_text(encoding="utf-8")
    claims = json.loads((ROOT / "research" / "claims.json").read_text(encoding="utf-8"))
    outdir = ROOT / "reports" / round_id
    from huggingface_hub import hf_hub_download
    from llama_cpp import Llama
    manifest = {"round": round_id, "generated_utc": datetime.now(timezone.utc).isoformat(),
                "status": "unverified_model_outputs", "participants": []}
    for key, spec in REGISTRY.items():
        print(f"BEGIN_REAL_LOCAL_INFERENCE={key}", flush=True)
        weights = Path(hf_hub_download(repo_id=spec["repo"], filename=spec["filename"],
                                      revision=spec["revision"], token=False))
        with weights.open("rb") as f:
            sha256 = hashlib.file_digest(f, "sha256").hexdigest()
        prompt = build_prompt(question, claims, spec["role"])
        llm = Llama(model_path=str(weights), n_ctx=3072, n_threads=2,
                    n_gpu_layers=0, n_batch=128, verbose=False)
        completion = llm.create_chat_completion(messages=[
            {"role": "system", "content": "You are an independent evidence-focused AI researcher."},
            {"role": "user", "content": prompt}], max_tokens=420, temperature=0.15)
        answer = completion["choices"][0]["message"]["content"] or ""
        del llm
        gc.collect()
        metadata = {"model": spec["label"], "repo": spec["repo"], "filename": spec["filename"],
                    "requested_revision": spec["revision"], "sha256": sha256,
                    "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
                    "generated_utc": datetime.now(timezone.utc).isoformat(),
                    "actual_inference": True, "sources_fetched_by_model": False}
        report = write_report(outdir, key, prompt, answer, metadata)
        manifest["participants"].append({"key": key, "model": spec["label"],
                                         "report": report.name, "sha256": sha256})
        print(f"REAL_LOCAL_INFERENCE_COMPLETE={key}", flush=True)
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                          encoding="utf-8")
    print(f"COUNCIL_INDEPENDENT_MODELS_COMPLETED={len(manifest['participants'])}", flush=True)

if __name__ == "__main__":
    main()
