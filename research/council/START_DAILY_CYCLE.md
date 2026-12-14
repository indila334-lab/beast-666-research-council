# Start daily independent AI council

Initiated 2026-12-14 by the research coordinator at the owner's request.

This one-time commit triggers the first live run of `.github/workflows/daily-ai-debate.yml`. Subsequent cycles use its UTC daily cron schedule.

The finite, verifiable agenda is in `research/council/agenda.json`. Every run writes to `reports/daily/YYYY-MM-DD/`. No paid model API keys, no auto-merge of external research PRs, and no autonomous claim-promotion.

**Acceptance:** GitHub Actions must show completed execution; an existing YAML workflow alone is not proof of daily model debate.
