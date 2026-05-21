# Source Pattern Synthesis

Purpose: preserve a low-token map of repeated workflow families across the
local `sources/` clones so maintenance passes can decide what to build without
re-reading every README.

Use this reference after `source-repos.md` metadata inventory and before
creating or updating skills. The generated matrix is evidence for clustering,
not a trust decision, popularity claim, or license review.

<!-- BEGIN SOURCE PATTERN MATRIX -->

# Source Pattern Matrix

- Scanned (UTC): `2026-05-20T23:24:26Z`
- Sources dir: `sources`
- Method: bounded scan of README, AGENTS, manifests, and top-level docs; no source code executed.

| Source | Top pattern families | First route | Risk notes | Evidence files |
|---|---|---|---|---|
| `auto-deep-researcher-24x7` | `cost/token`, `experiment loop`, `skill pack` | `$model-cost-router` | `package install`, `hook/plugin install`, `credential config`, `shell/process control` | `AGENTS.md`, `README.md`, `docs/architecture.md`, `docs/README_CN.md`, `docs/README_JP.md`, `docs/README_KR.md` |
| `claudetop` | `cost/token`, `experiment loop`, `ops control plane` | `$model-cost-router` | `binary/zip install` | `README.md` |
| `codealive-mcp` | `skill pack`, `context graph`, `mcp/tools` | `$auto-skill-safety-external-skill-intake` | `package install`, `hook/plugin install`, `shell/process control` | `Dockerfile`, `pyproject.toml`, `README.md` |
| `future-agi` | `agent reliability`, `cost/token`, `ops control plane` | `$auto-skill-build-agent-reliability-loop` | `package install`, `credential config`, `shell/process control` | `docker-compose.yml`, `package.json`, `README.md` |
| `llmwiki` | `memory/wiki`, `mcp/tools`, `cost/token` | `$repo-to-wiki` | `package install` | `docker-compose.yml`, `README.md` |
| `mcpjam-inspector` | `mcp/tools`, `agent reliability`, `ops control plane` | `$mcp-safety-review` | `binary/zip install`, `package install`, `credential config`, `shell/process control` | `package.json`, `README.md`, `docs/conversation-export-2025-09-17.md`, `docs/README.md` |
| `memsearch` | `memory/wiki`, `cost/token`, `agent reliability` | `$repo-to-wiki` | `package install`, `hook/plugin install`, `credential config`, `shell/process control` | `pyproject.toml`, `README.md`, `docs/architecture.md`, `docs/cli.md`, `docs/design-philosophy.md`, `docs/faq.md`, `docs/getting-started.md`, `docs/home/comparison.md` |
| `open-design` | `ops control plane`, `skill pack`, `cost/token` | `$workflow-launchpad` | `binary/zip install`, `package install`, `hook/plugin install`, `credential config` | `AGENTS.md`, `package.json`, `README.md`, `docs/adr/0001-centralize-daemon-startup.md`, `docs/agent-adapters.md`, `docs/architecture.md`, `docs/atoms.md`, `docs/blog-indexing-automation.md` |
| `roam-code` | `context graph`, `ops control plane`, `memory/wiki` | `$codebase-graph-scout` | `package install`, `hook/plugin install`, `credential config`, `shell/process control` | `AGENTS.md`, `Dockerfile`, `pyproject.toml`, `README.md`, `docs/audit_report_template.md`, `docs/ci-integration.md`, `docs/concepts/caller-metrics.md`, `docs/fresh-install-smoke.md` |
| `toolcast` | `api tool surface`, `mcp/tools`, `ops control plane` | `$openapi-to-mcp-skill` | `binary/zip install`, `package install` | `package.json`, `README.md` |

## Family Counts

| Family | Sources matched |
|---|---:|
| `cost/token` | 6 |
| `ops control plane` | 6 |
| `mcp/tools` | 4 |
| `skill pack` | 3 |
| `agent reliability` | 3 |
| `memory/wiki` | 3 |
| `experiment loop` | 2 |
| `context graph` | 2 |
| `api tool surface` | 1 |

## Use

- Treat this as a triage map, not a trust signal or popularity claim.
- Run `$sandbox-source-intake` and `$mcp-safety-review` before executing fresh repo code.
- Use `$repo-intelligence-brief` for one repo, this matrix for cross-repo pattern clustering, and `$skill-pack-factory` only after clusters are non-overlapping.

<!-- END SOURCE PATTERN MATRIX -->

## Decision Rules

- If one repo has a unique pattern, use `$repo-intelligence-brief` before
  building anything durable from it.
- If several repos point to the same pattern family, update the matching
  existing skill or create one narrow generated skill only when the current
  pack does not already own that behavior.
- If the strongest signal is a risky install, external skill pack, MCP server,
  hook, credential config, or binary download, run `$sandbox-source-intake`,
  `$auto-skill-safety-external-skill-intake`, or `$mcp-safety-review` before
  any build work.
- If the pattern is broad factual background, add or update a reference page
  instead of expanding a `SKILL.md`.
- If a trend or star-count claim is involved, verify it with current source
  evidence before writing it as fact.

## Current Pack Fit

Existing owner skills already cover most broad families:

| Pattern family | Existing owner |
|---|---|
| Context graph and repo maps | `$codebase-graph-scout` |
| Memory and wiki accumulation | `$agent-memory-ledger`, `$repo-to-wiki`, `$auto-skill-build-memsearch-codex-memory` |
| MCP/tool safety and conformance | `$mcp-safety-review`, `$mcp-server-lab`, `$auto-skill-build-mcp-conformance-harness` |
| OpenAPI and Swagger tool surfaces | `$openapi-to-mcp-skill` with `$mcp-safety-review` for credentialed or write-capable execution |
| Agent evals, traces, and reliability | `$auto-skill-build-agent-reliability-loop`, `$agent-observability` |
| Bounded experiments | `$experiment-loop-runner` |
| Skill packs and external prompt supply chain | `$auto-skill-safety-external-skill-intake`, `$skill-pack-factory` |
| Token and cost routing | `$low-token-context`, `$model-cost-router` |
| Ops control plane and launch coordination | `$workflow-launchpad` |
| UI design systems | `$open-design-ui-library` |

When a new source pattern appears, first ask whether it belongs as a tighter
update to one of these owners. Create a new skill only when the action is
materially different.
