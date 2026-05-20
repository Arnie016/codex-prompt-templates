# Workflow Control Plane Pattern

Last reviewed: 2026-05-21.

## Purpose

Capture the reusable launch pattern behind local daemons, background workers,
task APIs, multi-agent coordination, and release/status consoles. Use this with
`$workflow-launchpad` when a project needs one obvious place to start, stop,
inspect, verify, and recover the work.

This is source-backed inspiration only. Do not run the source projects, package
installers, Docker stacks, MCP servers, release binaries, or account/tool
integrations without the matching safety review.

## Sources Inspected

| Source | Commit inspected | License | Evidence | Trust notes |
|---|---|---|---|---|
| `sources/open-design` | `60bd58a` (`2026-05-19T23:59:48+08:00`) | Apache-2.0 | `README.md`, `docs/architecture.md`, `docs/adr/0001-centralize-daemon-startup.md` | Local daemon, `child_process` agent transport, BYOK config, ports, IPC, MCP setup; not executed. |
| `sources/roam-code` | `807bd69` (`2026-05-18T22:59:59+03:00`) | Apache-2.0 | `README.md`, command tables, MCP/tool descriptions | CLI/MCP surface, leases, modes, ledgers, hooks/plugin material; not executed. |
| `sources/future-agi` | `a07f982` (`2026-05-18T23:44:48+05:30`) | Apache-2.0 | `INSTALLATION.md`, `docker-compose.yml`, `README.md` | Large Compose stack with workers, gateways, stores, code executor, credentials; not executed. |
| `sources/toolcast` | `18b5d90` (`2026-05-19T01:32:11+05:30`) | MIT | `README.md`, `package.json` | API-to-tool pattern and task/status examples; binary/package install paths were not run. |

## Reusable Pattern

An effective control plane makes operations explicit before work begins:

1. **Command surface**: one documented way to `start`, `stop`, `restart`,
   `status`, `logs`, `inspect`, and `check`.
2. **Lifecycle ownership**: client commands, daemon/server startup, sidecar
   startup, and worker startup have separate owners. Thin clients should not
   import or evaluate privileged startup paths.
3. **Runtime state**: local data roots, SQLite/WAL files, caches, artifacts,
   credentials, namespaces, ports, sockets, and log files are named and
   gitignored.
4. **Status first**: status/log/health commands answer "what is running,
   where, and with which config" before an agent edits or deploys.
5. **Worker and queue shape**: background workers, queues, long jobs, and
   per-queue concurrency are visible, not hidden behind one opaque process.
6. **Agent coordination**: multi-agent work gets write scopes, read-only
   dependencies, leases or ownership claims, mode gates, and merge order.
7. **Safety boundary**: any daemon, MCP server, API-to-tool bridge, shell
   command, account tool, browser/session tool, or credential path has an
   explicit trust decision before use.
8. **Recovery path**: stale locks, bad ports, half-started daemons, interrupted
   workers, corrupt local state, and schema migrations have a documented stop
   or restore path.

## Codex Launch Contract

When a project has daemons, workers, queues, MCP/tool servers, release tasks, or
parallel agents, add this to the launch brief:

```md
## Control Plane
Command surface:
Runtime state:
Lifecycle owner:
Ports/namespaces:
Status/logs:
Workers/queues:
Agent scopes/leases:
Trust boundaries:
Verification:
Stop/recover:
```

Keep it concise. The goal is to prevent Codex from guessing which process owns
state, where logs live, which command is authoritative, or whether a tool is
safe to call.

## Routing Boundaries

- Use `$workflow-launchpad` for launch-time command, state, status, and
  coordination setup.
- Use `$auto-skill-build-agent-reliability-loop` when the control plane becomes
  production agent policy: traces, evals, guardrails, budgets, shadow traffic,
  or release gates.
- Use `$mcp-safety-review` before trusting an MCP server, API-to-tool bridge, or
  tool surface with filesystem, shell, account, browser, credential, payment, or
  cloud side effects.
- Use `$agent-observability` or
  `$auto-skill-build-agent-run-ledger-dashboard` for local run ledgers after the
  launch contract is clear.

## Validation

- The launch brief names the exact status/log/health command before execution.
- Runtime state and credentials are separate from source-controlled files.
- Multi-agent work has non-overlapping write scopes or an explicit lease.
- Every side-effecting tool path has a safety decision before it is run.
- Recovery instructions exist for stopping or restarting the control surface.

## Open Questions

- The automation did not verify external star counts, release downloads, or
  popularity claims.
- The automation did not run Docker, package managers, binaries, MCP servers,
  source code, or installers from any inspected source.
