# Codex Supercharge Feedback Loop

Purpose: keep Codex Supercharge work closed-loop. Every meaningful create,
edit, review, grade, or validation pass should leave a compact local trail that
future Codex sessions, subagents, and automations can read before continuing.

Last reviewed: 2026-05-21.

## Files

```text
plugins/codex-supercharge/.agent-runs/
  supercharge-feedback.jsonl
  supercharge-status.md
  evals.md
```

These files are local runtime state. They are ignored by git and excluded by
the public export helpers.

## Event Schema

Each `supercharge-feedback.jsonl` line is a feedback batch:

- `ts_utc`: UTC timestamp
- `task`: short task label
- `actor`: `codex`, an automation id, or a subagent label
- `action`: `created`, `edited`, `reviewed`, `graded`, `validated`, or similar
- `commands`: validation commands or checks that informed the score
- `notes`: concise human-readable context
- `artifacts`: per-file evaluations with `path`, `kind`, `score`, `grade`,
  `status`, checks, and findings
- `summary`: artifact count, grade counts, status counts, and average score

## Artifact Evaluators

The local evaluator is deterministic:

- skills: frontmatter, folder/name match, trigger language, skip condition,
  workflow/commands, and validation
- references/docs: title, purpose, evidence/review cues, handoff support, and
  substance
- scripts: shebang, executable bit, Python syntax or `bash -n`, and main/strict
  mode cues
- metadata: plugin name, description, skills path, capabilities, and default
  prompt

The evaluator does not run untrusted project code. Script checks are syntax
checks only.

## Handoff Contract

Before starting substantial Supercharge work:

1. Read `.agent-runs/supercharge-status.md` if it exists.
2. Check the latest follow-up queue for weak artifacts or repeated feedback.
3. Use the relevant owner skill for the requested work.
4. After edits and validation, append a new feedback batch.
5. Convert repeated findings into deterministic checks, helper fixtures, or a
   new eval case.

## Commands

Evaluate changed artifacts:

```bash
python3 plugins/codex-supercharge/scripts/supercharge_feedback.py evaluate \
  --plugin-root plugins/codex-supercharge \
  --task "Update Supercharge feedback loop" \
  --action edited \
  --artifact plugins/codex-supercharge/scripts/supercharge_feedback.py \
  --artifact plugins/codex-supercharge/references/supercharge-feedback-loop.md \
  --command "make -C plugins/codex-supercharge ci"
```

Evaluate the full pack:

```bash
python3 plugins/codex-supercharge/scripts/supercharge_feedback.py evaluate \
  --plugin-root plugins/codex-supercharge \
  --task "Full Supercharge feedback sweep" \
  --action evaluated
```

Read recent batches:

```bash
python3 plugins/codex-supercharge/scripts/supercharge_feedback.py report \
  --runs-dir plugins/codex-supercharge/.agent-runs \
  --last 5
```

## Feedback Promotion Rules

- One-off weak scores stay in `.agent-runs/supercharge-status.md`.
- Repeated weak scores become `validate_helpers.sh` fixtures or
  `plugin_discovery_audit.py` / `skill_audit.py` checks.
- Repeated workflow confusion becomes a router, boundary, or skill-index update.
- Repeated safety findings route through `$mcp-safety-review` or
  `$auto-skill-safety-mcp-secret-guard`.
- Repeated production reliability gaps route through
  `$auto-skill-build-agent-reliability-loop`.

## Validation

- Feedback JSONL appends without rewriting older batches.
- `supercharge-status.md` names the latest batch and follow-up queue.
- `evals.md` lists feedback-derived regression candidates.
- Public sync excludes `.agent-runs/`.
