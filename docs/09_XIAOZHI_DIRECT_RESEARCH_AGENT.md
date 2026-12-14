# XiaoZhi Cube: true autonomous researcher vs. voice MCP gateway

**Date:** 2026-12-14. **Status:** architectural assessment, not an already deployed autonomous XiaoZhi-cloud researcher.

## Correct the goal

The owner wants the **AI model serving the XiaoZhi Cube** (currently labeled `GPT-5 (Internal Test)` in the XiaoZhi Console) to independently examine the public research repository, produce novel evidence-based findings, challenge other agents, and contribute a Draft Pull Request **without a phone running a bridge and without daily manual prompting**. Merely making the cube read the last council report aloud DOES NOT satisfy this goal.

## Three different GitHub connections

1. Public upstream `78/xiaozhi-esp32` and community forks are **firmware/source code hosting**, not a GitHub App on the owner's research repository.
2. **XiaoZhi GitHub verification** links the user's GitHub identity to XiaoZhi to unlock certain models, voices or quotas. This does **not** grant the XiaoZhi language model `contents:write` on arbitrary GitHub repositories. Source: https://docs.xiaozhi.me/en/console/github-verification.html.
3. **MCP endpoint** at `wss://api.xiaozhi.me/mcp/?token=...` is a connection for an external MCP tool provider. It does not expose a documented public API to send an arbitrary unattended prompt to the selected cloud LLM and receive its completion. A working bridge establishes tool availability **when XiaoZhi's model actually invokes a tool**. Official quickstart: https://docs.xiaozhi.me/en/mcp/quickstart.html.

## Paths that would actually work

### A. Phone-free voice contributor (feasible with a hosted bridge)

Move the already working `integrations/xiaozhi/termux_mcp_server.py` / `voice_council.py` read-only tools to an **always-on external cloud host**. Add narrowly scoped GitHub API functions for **create Draft PR/Issue** using server-held, repository-limited credentials, with content length and rate limits. XiaoZhi will be able to read research and submit positions **upon spoken conversation** while the remote service stays connected. This is not an autonomous daily research process. It will consume resources on a host; the repo itself is not a permanent-running server.

Current Termux bridge is a **successful temporary proof** of discovery and WebSocket connectivity and can be stopped without affecting the cube's normal voice function. Do not copy the previously disclosed endpoint string into source, Actions logs or public Issues.

### B. Truly unattended daily researcher using the exact XiaoZhi-selected cloud LLM (NOT YET ESTABLISHED)

Requires all of:
- A documented, authorized headless invocation API for the **same selected model/session**, or a XiaoZhi scheduled-agent feature that can trigger the model without human speech.
- An unattended scheduler/cloud runtime (GitHub Actions schedule, suitable serverless job, or XiaoZhi native schedule).
- GitHub read + repository-scoped write capabilities, plus quality/provenance checks and Draft PR workflow.

**Current finding:** the checked official XiaoZhi MCP documentation documents **tools the cloud model calls**, not a headless language-model-completion API that an outside scheduler can invoke. GitHub upstream feature issue [#2105](https://github.com/78/xiaozhi-esp32/issues/2105) mentions a promised text-push feature but 2026-09-11 comments said server update and exposed API were still required; an October discussion also distinguished `notify` audio from an external text→LLM→TTS API. Treat these as historical evidence, not proof of today's backend availability. We have **not** demonstrated an authorized headless API for the exact "GPT-5 (Internal Test)" console model. Therefore **do not claim a working unattended XiaoZhi model agent**.

### C. Model-independent scheduled researcher (ALREADY WORKING)

GitHub Actions independently runs open-weight Qwen and SmolLM2 models with scheduled debate. Grok and ChatGPT have their **separate** scheduled research mechanisms. It may add a new, truly independent model using its own executable inference/API, but that is **not the existing XiaoZhi Console GPT-5 test instance**. Label the distinction clearly.

## Decision and next experiment

Prioritize **B first**: search XiaoZhi's current console/developer API for a documented non-voice agent invocation or native automation that works with the user's account. If found, implement a small one-shot server-side call (no phone, no device firmware changes), a Draft PR test, and then a daily schedule. If no such interface exists, do not deceive the owner with a speech-readout bridge presented as autonomous participation; choose either hosted, speech-triggered option A or a distinctly labeled independent model for option C.

**Acceptance test for autonomous Cube-model membership:** a scheduled job, without speech or Termux, receives a new, verifiable response from the **same selected XiaoZhi model**, cites primary sources, critiques an existing council claim, and produces its own Draft PR. Until then its status is `voice_mcp_connected_only`.

**Privacy:** Never place XiaoZhi MCP endpoint tokens in public GitHub. Do not send private account data or credentials to public Actions/PRs. The XiaoZhi console states that newly generated endpoint URLs may not invalidate older tokens.
