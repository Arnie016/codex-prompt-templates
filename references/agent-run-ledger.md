# Agent Run Ledger (Local)

This pack uses a lightweight local ledger to track Codex/agent work over time.
It is inspired by terminal dashboards like `sources/claudetop`, but it avoids
depending on proprietary telemetry formats.

## Files

```text
.agent-runs/
  runs.jsonl
  supercharge-feedback.jsonl
  supercharge-status.md
  evals.md
```

## Entry schema (JSONL)

Each line is a standalone JSON object:

- `ts_utc`: ISO-8601 UTC timestamp (`...Z`)
- `task`: short description
- `model`: model id/name (optional)
- `status`: `ok|partial|fail|skip`
- `notes`: optional one-line notes
- `duration_s`: optional elapsed seconds
- `commands`: list of shell commands executed (optional)
- `repo_root`, `branch`, `head_sha`: git metadata when available
- `git_diff`: current uncommitted delta summary when available
  - `files_changed`
  - `lines_added`
  - `lines_removed`

## Why this exists

- Makes run-to-run progress measurable (even without token/cost telemetry).
- Enables cheap retrospectives: failures, time sinks, repeated fixes.
- Keeps “what changed” visible (git deltas) without heavy tooling.

## Tools

- Append: `plugins/codex-supercharge/scripts/agent_runs_append.py`
- Report: `plugins/codex-supercharge/scripts/agent_runs_report.py`
- Supercharge artifact feedback:
  `plugins/codex-supercharge/scripts/supercharge_feedback.py`

Use `supercharge_feedback.py` only for Codex Supercharge pack artifacts. Keep
general repo work in `runs.jsonl`.
