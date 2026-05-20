# MCP Conformance Harness

Purpose: preserve a compact, source-backed workflow for turning MCP server
inspection into repeatable local or CI gates.

Last reviewed: 2026-05-20

## Evidence

Local source: `sources/mcpjam-inspector`

Reviewed files:

- `sources/mcpjam-inspector/README.md`
- `sources/mcpjam-inspector/cli/README.md`
- `sources/mcpjam-inspector/docs/cli/ci.mdx`
- `sources/mcpjam-inspector/docs/cli/server-inspection.mdx`
- `sources/mcpjam-inspector/docs/cli/tools-resources-prompts.mdx`
- `sources/mcpjam-inspector/docs/cli/oauth-conformance.mdx`
- `sources/mcpjam-inspector/docs/sdk/reference/protocol-conformance.mdx`
- `sources/mcpjam-inspector/docs/sdk/reference/oauth-conformance.mdx`
- `sources/mcpjam-inspector/cli/src/commands/conformance.ts`
- `sources/mcpjam-inspector/cli/src/commands/server.ts`
- `sources/mcpjam-inspector/cli/tests/conformance.test.ts`
- `sources/mcpjam-inspector/cli/package.json`
- `sources/mcpjam-inspector/package.json`
- `sources/mcpjam-inspector/LICENSE`
- `sources/mcpjam-inspector/SECURITY.md`

Code executed from source: none.

## Source Intake Report

Repo: `MCPJam/inspector`

Local path:
`sources/mcpjam-inspector`

Inventory evidence: HEAD `0859eed`, commit timestamp
`2026-05-18T13:04:44-07:00`, size `89M`, license file `LICENSE`.

License: Apache-2.0 for most content, with a notice that some historical server
service/evals paths may have separate licensing if present.

Runtime: Node.js/TypeScript workspace. CLI package requires Node `>=20.0.0`.

Install risk: do not run installers or downloaded desktop binaries during
automation. `npx @mcpjam/cli@latest` downloads remote code and should be
treated as an execution step, not source inspection. If used in a harness, pin a
version where practical and pass `--no-telemetry` or set
`MCPJAM_TELEMETRY_DISABLED=1`.

Useful patterns:

- breadth-first `server probe` and `server doctor`
- JSON artifacts for agent-readable triage
- protocol, OAuth, and apps conformance suites
- `--reporter junit-xml` and `json-summary` for CI artifacts
- `server export` before/after diffing for tool-surface regressions
- credentials-file handoff rather than token extraction from logs
- redacted debug artifacts and tests for credential conflict handling

Do not run:

- fresh desktop installers or Docker images without a separate review
- unpinned remote `npx` in sensitive projects without user approval
- tool calls that trigger writes or external side effects unless scoped

Next action:

- Use this as pattern inspiration for `$auto-skill-build-mcp-conformance-harness`.
- Continue using `$mcp-safety-review` before installing or executing fresh MCP tooling.

## Repo Intelligence Brief

### What It Is

MCPJam Inspector is a multi-package TypeScript workspace for MCP debugging,
inspection, CLI testing, SDK conformance checks, apps/UI rendering, and CI
release gates.

### Why It Matters

MCP servers can fail at several different layers: transport, OAuth discovery,
MCP initialization, tool/resource/prompt schema, UI metadata, or release-time
tool-surface drift. The durable pattern is to separate those phases and produce
machine-readable evidence instead of one manual "it works" check.

### Architecture

Evidence from `repo_snapshot.sh` shows top-level workspaces for `cli`, `sdk`,
`mcp`, `mcpjam-inspector`, `design-system`, and `soundcheck`. Candidate entry
points include `cli/src/index.ts`, `cli/src/commands/server.ts`,
`cli/src/commands/conformance.ts`, `sdk/src/index.ts`, and `mcp/src/server.ts`.

### Setup Commands

For source review, no setup is required. For real harness use, prefer an
already-installed or pinned CLI. Example shape:

```bash
mcpjam --no-telemetry server probe --url "$MCP_SERVER_URL" --quiet --format json
mcpjam --no-telemetry server doctor --url "$MCP_SERVER_URL" --format json
mcpjam --no-telemetry protocol conformance-suite --config ./protocol-conformance.json --reporter junit-xml
```

### Extension Points

- Generate a project-local `protocol-conformance.json` from known server
  capabilities.
- Generate `oauth-matrix.json` from supported registration strategies.
- Add a release-diff job that sorts and compares `server export` output.
- Store JSON/JUnit reports as CI artifacts while keeping credentials in secrets.

### Useful Patterns To Steal

- Start with read-only probes, then add connected checks after auth is clear.
- Treat OAuth conformance as targeted flow evidence, not a complete security
  review.
- Separate raw JSON output from CI reporter output.
- Prefer credentials files or environment secrets; never paste live tokens into
  committed config.
- Redact debug artifacts and verify auth-source conflicts.

### Risks And Trust Notes

- The CLI has anonymous telemetry enabled by default according to its docs and
  source; use explicit opt-out in automation.
- `server doctor` and `tools call` can connect to real services and may call
  server code. Run against disposable or scoped targets first.
- `tools call --ui` executes a tool once before rendering; do not use it for
  side-effect tools unless the action is safe and intended.
- Debug reports are evidence artifacts, not credentials files.

### First Three Codex Projects

1. Add a project-local MCP health check using `server probe` and `server doctor`.
2. Add protocol/OAuth/apps conformance suite configs for the server's supported
   matrix.
3. Add a release-diff job that fails when the exported tool schema changes
   unexpectedly.

### Smallest Valuable Build

Create a harness plan with target URL/stdio command, auth mode, read-only
checks, conformance suites, artifacts, secret handling, and pass/fail gates.

## Harness Template

```md
# MCP Harness Plan
Target:
Transport/auth:
Read-only checks:
Conformance suites:
Tool-surface diff:
Secrets:
Artifacts:
Pass/fail gates:
Known skips:
```

## Open Questions

- Whether a given project should use `mcpjam` CLI, SDK-level tests, or a custom
  MCP client depends on its runtime and CI constraints.
- Stdio-only servers need either local stdio checks or an HTTP bridge for
  protocol conformance.
- OAuth conformance matrix should be generated from real server support, not
  assumed from trend claims.
