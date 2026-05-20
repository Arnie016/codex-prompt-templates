# Future AGI Agent Reliability Loop

Last reviewed: 2026-05-20.

## Purpose

Capture the reusable workflow pattern from `sources/future-agi` without
depending on its full platform install. The durable pattern is a closed agent
reliability loop:

```text
simulate scenarios -> evaluate outputs -> protect live requests -> monitor traces
-> optimize prompts/models/tools -> add failures back to evals
```

Use this as inspiration for Codex workflows that need production-grade agent
quality, not as an endorsement to run the source stack unreviewed.

## Source Intake Report

Repo: `https://github.com/future-agi/future-agi.git`

Local path:
`sources/future-agi`

Commit inspected: `a07f982a83d2b569009951502dab0af70b2e2362`
(`2026-05-18T23:44:48+05:30`).

Disk size: about 195 MB for this shallow clone. Overall `sources/` size was
about 723 MB at review time.

License: Apache-2.0 in `LICENSE`.

Runtime: Python/Django backend, Go gateway, React/Vite frontend, Docker Compose
stack, Temporal, Postgres, ClickHouse, Redis, MinIO, and a code executor.

Install risk: do not run the installer or full compose stack during automation
maintenance. `INSTALLATION.md` describes a `code-executor` service that requires
`privileged: true`, and the stack touches multiple data stores and service
credentials. Treat the repo as source inspiration unless a separate safety
review is requested.

Telemetry/trust note: the README says self-hosted telemetry can be disabled via
`FUTURE_AGI_TELEMETRY_DISABLED=1`; this pass did not run the code or verify
runtime telemetry behavior.

## Repo Intelligence Brief

### What It Is

Future AGI is an open-source agent reliability platform. The README presents
five core loops: simulation, evaluation, protection, monitoring, and
optimization. The codebase includes an OpenAI-compatible Go gateway, Django
control plane, tracing, evals, simulations, and frontend dashboards.

### Why It Matters

The useful Codex pattern is not the specific product. It is the system boundary:
quality is handled as a loop across gateway policy, trace data, eval groups,
guardrails, budgets, and shadow experiments instead of as isolated prompts.

### Architecture Evidence

- `agentcc-gateway/README.md` describes an OpenAI-compatible gateway for route,
  cache, govern, guard, and observe behavior.
- `agentcc-gateway/config.example.yaml` contains provider mappings, routing
  strategies, retries, model fallbacks, cache settings, cost tracking,
  guardrails, RBAC, budgets, audit logs, OpenTelemetry, Prometheus, alerting,
  privacy redaction, tool policy, MCP, and A2A configuration.
- `agentcc-gateway/internal/pipeline/engine.go` shows a request pipeline with
  sequential pre-request plugins, provider call, sequential post plugins, and
  parallel post observers.
- `agentcc-gateway/internal/guardrails/guardrail.go` defines pre/post
  guardrail stages plus block, warn, and log actions.
- `agentcc-gateway/internal/guardrails/policy/policy.go` defines request policy
  modes: log-only, disabled, strict, and none.
- `agentcc-gateway/internal/guardrails/mcpsec/toolguard.go` checks allowed
  servers, blocked tools, injection patterns, custom patterns, and per-tool
  rate limits around MCP tool calls.
- `agentcc-gateway/internal/budget/budget.go` tracks hierarchical spend across
  org, team, user, key, tag, and per-model caps.
- `agentcc-gateway/internal/plugins/cost/cost.go` calculates per-request model
  cost from usage metadata and model pricing, skipping exact cache hits.
- `futureagi/agentcc/models/request_log.py` records model, provider, resolved
  model, latency, tokens, cost, status, cache, fallback, guardrail, key, user,
  session, routing strategy, bodies, headers, and guardrail results.
- `futureagi/agentcc/models/guardrail_policy.py` stores named global,
  project, or key-scoped guardrail policies with enforce/monitor modes.
- `futureagi/agentcc/models/shadow_experiment.py` models mirrored traffic from
  a source model to a shadow model with sample rate and comparison counts.
- `futureagi/model_hub/services/eval_group.py` applies eval groups to
  observation spans, simulations, datasets, prompts, and experiments.
- `futureagi/tracer/utils/trace_scanner.py` scans sampled traces, writes issues,
  embeds root-span inputs, and matches failed clusters to nearest successful
  traces.
- `futureagi/model_hub/system_evals/agent/customer_agent_prompt_conformance.yaml`
  is an example rubric for checking prompt/persona/behavior conformance.
- `futureagi/model_hub/system_evals/tests/test_validators.py` shows golden tests
  for deterministic eval validators.

### Useful Patterns To Steal

1. **Gateway policy before model swaps**: model routing, fallback, budgets,
   cache, tool policy, and guardrails should be configured as a policy layer,
   not hidden in application code.
2. **Sequential safety gates, parallel observers**: security and budget checks
   run in deterministic order before provider calls; logging, audit, metrics,
   alerting, and tracing can run after the response.
3. **Monitor before enforce**: new guardrails need log/monitor mode, false
   positive review, and explicit fail-open/fail-closed behavior before they
   block production traffic.
4. **Shadow tests need side-effect isolation**: mirrored traffic is useful for
   model comparison only when the shadow path cannot call real tools or mutate
   accounts, payments, files, or customer state.
5. **Failed traces become eval cases**: sampled production failures should be
   clustered, reduced to representative cases, and versioned into regression
   suites.
6. **Cost and reliability are the same loop**: token usage, cache hits,
   provider choice, fallback, and budget thresholds should be part of the same
   release gate as quality scores.

## Codex Translation

For personal/local Codex work, start with lightweight files:

```text
.agent-runs/runs.jsonl
evals/
  golden.md
  safety.md
  cost-latency.md
agent-policy.md
guardrails.md
trace-failures.md
```

For production software, require the same sections in a design or PR:

- request IDs and trace/span propagation
- provider/model mapping and fallback rules
- token/cost capture and budget thresholds
- prompt/tool/eval version IDs
- pre/post guardrails and staged rollout mode
- privacy redaction and audit log policy
- shadow/canary sample rate and side-effect isolation
- trace failure clustering and regression-case promotion

## Safety Notes

- Do not store provider keys in copied gateway config; use environment variables
  or a reviewed secret manager.
- Do not run fresh MCP servers from a gateway until `$mcp-safety-review` has
  classified their tools and data exposure.
- Do not enable request/response body logging around proprietary prompts or user
  data without redaction and retention rules.
- Do not execute untrusted eval code or full code-executor stacks during routine
  source study; the Future AGI install docs call out a privileged executor.
- Treat README performance and feature claims as source claims unless reproduced
  with the committed benchmark harness in the target environment.

## Open Questions

- The automation did not verify external star counts, package release versions,
  hosted docs, or benchmark results over the network.
- The automation did not run Go, Python, Docker, npm, or installer commands from
  the source clone.

