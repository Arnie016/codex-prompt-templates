# Codex Supercharge Skill Routing Boundaries

Last reviewed: 2026-05-20.

## Purpose

Keep overlapping Codex Supercharge skills from competing for the same request.
Use this reference when a prompt mentions agents, evals, traces, costs,
guardrails, MCP, or safety and more than one skill looks plausible.

## Boundary Matrix

| Request shape | Primary skill | Why |
|---|---|---|
| Broad "which workflow should I use?" prompt | `$codex-supercharge-router` | Chooses the workflow before loading more context |
| New repo/day with daemons, workers, queues, sidecars, status/log commands, task APIs, or multi-agent leases | `$workflow-launchpad` | Defines the command/state/lifecycle/status/verification contract before execution |
| Local run ledger, task history, or recent work dashboard | `$auto-skill-build-agent-run-ledger-dashboard` | Appends/summarizes `.agent-runs/runs.jsonl` |
| Codex Supercharge artifact grades, edit feedback, subagent handoff, or automation status | `$auto-skill-build-supercharge-feedback-loop` | Appends local graded feedback and refreshes `.agent-runs/supercharge-status.md` |
| Lightweight run/eval/cost tracking for personal Codex work | `$agent-observability` | Tracks local outcomes without a production gateway |
| Production agent release with traces, eval groups, guardrails, budgets, shadow traffic, or gateway policy | `$auto-skill-build-agent-reliability-loop` | Owns closed-loop production reliability |
| One bounded benchmark or iterative experiment | `$experiment-loop-runner` | Controls think/execute/verify/reflect cycles |
| Choosing model tier or measuring token/cost tradeoffs for one workflow | `$model-cost-router` | Handles cost routing when there is no live policy layer |
| MCP server trust, install, permissions, or tool blast radius | `$mcp-safety-review` | Decides whether/how a tool surface can be used |
| MCP config snippets, logs, or possible inline secrets | `$auto-skill-safety-mcp-secret-guard` | Redacts and normalizes credentials |
| Manual MCP inspection, debugging, or integration | `$mcp-server-lab` | Explores one server after safety intake |
| Repeatable MCP CI, conformance, release diff, or JUnit/XML gate | `$auto-skill-build-mcp-conformance-harness` | Turns inspection into an automated gate |
| OpenAPI/Swagger spec to agent tools, MCP bridge, or generated API skill | `$openapi-to-mcp-skill` | Audits the API surface and groups operations into workflows before exposure |
| Importing third-party skill packs, slash commands, hooks, or prompt catalogues | `$auto-skill-safety-external-skill-intake` | Reviews prompt/tool supply-chain risk before install |
| Comparing multiple local source clones before building skills/references | `$auto-skill-build-source-pattern-synthesis` | Clusters repeated workflow families before skill creation |
| Frontend UI, dashboards, landing pages, mobile flows, visual refreshes, or design-system selection | `$open-design-ui-library` | Picks local/source design systems, token mappings, and craft gates before styling |

## Tie Breakers

- Production beats local. If the workflow affects live users, tools, accounts,
  payments, customer data, or production budgets, choose the reliability loop
  or MCP safety skill before lightweight observability.
- Repeatable gates beat manual inspection. If the user asks for CI, release
  diffs, JUnit/XML, protocol conformance, or regression snapshots, choose the
  MCP conformance harness instead of the MCP lab.
- Safety precedes execution. If a fresh repo, installer, MCP server, or tool
  requests broad filesystem, shell, browser, account, network, or credential
  access, run safety/source intake before running it.
- API surface precedes generated bridges. If an OpenAPI/Swagger spec becomes
  tools, first classify operations with `$openapi-to-mcp-skill`; then run
  `$mcp-safety-review` before serving/installing a bridge when credentials,
  writes, destructive methods, admin paths, or account data are present.
- Prompt supply chain precedes skill creation. If the input is an external
  `SKILL.md`, slash-command pack, hook plugin, or upstream catalogue, use
  `$auto-skill-safety-external-skill-intake` before turning it into a local
  Supercharge skill.
- Launch control precedes process work. If a project has local daemons,
  sidecars, queues, task APIs, status/log commands, or multi-agent leases, use
  `$workflow-launchpad` to define the control plane before starting or editing
  those surfaces.
- Existing product UI precedes inspiration. If a repo already has tokens,
  themes, primitive components, or screenshot baselines, inspect and preserve
  that system before using OpenDesign as an influence.
- Design spec beats style library. If the user supplied Figma, brand, or
  accessibility requirements, follow those first and use `$open-design-ui-library`
  only for craft checks that do not conflict.
- Multi-repo synthesis precedes skill batches. If the user asks to harvest
  patterns from several local clones, build a source pattern matrix before
  loading skill factory context.
- Cost routing is local until it is policy. Use `$model-cost-router` for model
  selection and measurement. Use the reliability loop when cost decisions are
  enforced by gateways, budgets, cache policy, fallbacks, or production alerts.
- Experiments are bounded. Use `$experiment-loop-runner` for repeated trials
  with stop conditions. Use the reliability loop when experiments feed release
  gates, guardrails, or shadow/canary traffic.
- Feedback handoff is pack-local. Use
  `$auto-skill-build-supercharge-feedback-loop` after Supercharge artifact
  changes; use `$agent-observability` for general repo run history and
  `$auto-skill-build-agent-reliability-loop` for production agent traces.

## Audit Notes

This boundary reference was added after the pack grew to 26 skills. The main
overlap risk was not duplicate skill bodies; it was broad trigger language
around "observability", "experiments", "cost", "guardrails", and "MCP evals".
The durable fix is to make the router choose the owner skill based on blast
radius, repeatability, and whether the input is one repo, many repos, or an
external prompt/tool supply chain.

The workflow control-plane boundary was added after source-pattern synthesis
found repeated daemon/status/queue/lease patterns in `open-design`, `roam-code`,
`future-agi`, and `toolcast`. Keep it launch-time only; production reliability
policy still belongs to `$auto-skill-build-agent-reliability-loop`.

The UI routing boundary was added after review found `$open-design-ui-library`
indexed but not routed from the router/default prompt. Keep it focused on
visual systems, tokens, component shape, state coverage, and browser-visible
craft validation.

The OpenAPI/API-to-tool boundary was added after review of `sources/toolcast`
and `sources/roam-code` showed two useful patterns: endpoint-to-tool generation
and capability manifests carrying `ai_safe`, `mcp_expose`, `side_effect`, and
`destructive` metadata. Keep API conversion under `$openapi-to-mcp-skill`;
execution trust and credential handling still belong to `$mcp-safety-review`.
