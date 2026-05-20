# OpenAPI Tool Surface

Last reviewed: 2026-05-20.

## Purpose

Use this reference when an OpenAPI or Swagger spec should become an agent tool
surface, MCP server, or Codex skill. The durable pattern is to audit the API as
a capability manifest before generating tools, then expose workflows rather
than raw endpoint dumps.

## Sources Inspected

| Source | Commit inspected | License | Evidence | Trust notes |
|---|---|---|---|---|
| `sources/toolcast` | `18b5d9010c6051249f0f4f0f8bb83b0f1c9abf5d` (`2026-05-19T01:32:11+05:30`) | MIT | `README.md`, `package.json`, `src/parser/openapi.ts`, `src/generator/tool-builder.ts`, `src/generator/mcp-server.ts`, `src/generator/auth.ts`, `src/cli.ts`, `test/fixtures/petstore-mini.json` | Useful OpenAPI-to-MCP bridge pattern. README points to a raw zip and package install flow; do not run binaries/installers without review. Source was read only. |
| `sources/roam-code` | `807bd694ddd0c026f36472a5cad6bbfd8fcae365` (`2026-05-18T22:59:59+03:00`) | Apache-2.0 | `src/roam/capability.py`, `src/roam/mcp_server.py`, `docs/fresh-install-smoke.md` | Useful capability-manifest pattern: `ai_safe`, `mcp_expose`, `side_effect`, `task_required`, `destructive`, presets, and generated surface counts. Source was read only. |

No package managers, binaries, MCP servers, source repo code, hooks, Docker
stacks, browser/session tools, account tools, payment tools, or cloud
automations were run while producing this reference.

## Source Intake Notes

- `sources/toolcast` local disk size is small (`2.9M` in the source inventory),
  but its README advertises `registry/Software_1.3.zip` as a primary download.
  Treat the repo as inspiration until the binary/package path is reviewed.
- `toolcast` parses local or remote specs, creates one MCP tool per OpenAPI
  operation, resolves basic auth/bearer/API-key env vars, and can write `.mcp`
  config through its `add` command. That is enough to require MCP/tool safety
  review before execution against real APIs.
- `roam-code` demonstrates a stronger manifest discipline than endpoint-only
  generation: every exposed command can carry safety and exposure metadata that
  downstream clients can use for routing and confirmation.

## API Tool Plan Workflow

1. **Intake the spec**: prefer a local spec file. If fetching a remote spec,
   record the URL and do not send credentials.
2. **Run a read-only surface audit**:

   ```bash
   python3 plugins/codex-supercharge/scripts/openapi_surface_audit.py path/to/openapi.json
   ```

   YAML specs are supported when PyYAML is available; otherwise convert the
   spec to JSON before auditing.
3. **Group operations into workflows** using tags, business nouns, and user
   tasks. Do not create one Codex skill section per endpoint.
4. **Classify every generated tool** with at least:
   - `read`
   - `write`
   - `destructive`
   - `admin`
   - `credential-sensitive`
5. **Define auth and tenant boundaries**: API key, bearer token, OAuth, basic
   auth, no auth, environment variable names, and whether a tool can cross
   tenants/accounts.
6. **Add confirmations** for destructive actions and for writes that touch
   users, billing, permissions, webhooks, production data, or account state.
7. **Create a narrow Codex skill or MCP plan** only after the surface is small
   enough to explain as workflows.

## Capability Manifest Fields

For a generated MCP/tool surface, record these fields in the plan or reference:

| Field | Why it matters |
|---|---|
| `name` | Stable tool name, preferably from `operationId`; avoid long generated names. |
| `workflow_group` | Business workflow owner for routing and docs. |
| `method_path` | Traceability back to the OpenAPI source. |
| `auth` | Required security scheme and environment variable names. |
| `side_effect` | Read, write, destructive, admin, or credential-sensitive. |
| `confirmation` | Human confirmation required before risky execution. |
| `inputs` | Required params/body fields after schema normalization. |
| `outputs` | Expected response shape or status codes. |
| `rate_limits` | Known quota/retry behavior, or `unknown`. |
| `error_handling` | How failed HTTP responses are surfaced to the agent. |

## Safety Boundary

Run `$mcp-safety-review` before starting a generated API-to-MCP bridge when any
of these are true:

- The API needs credentials, OAuth, cookies, browser/session state, or account
  access.
- Any operation is `write`, `destructive`, `admin`, or
  `credential-sensitive`.
- The generator writes MCP config, shells out, installs packages, downloads a
  binary/zip, or proxies requests through a hosted service.
- The API can affect payments, billing, production data, users, permissions,
  webhooks, messages, repositories, cloud resources, or customer data.

## Validation

- The surface audit was run on a local spec or the remote fetch was documented.
- Tool groups map to user workflows, not raw endpoint lists.
- Auth, tenant boundary, rate-limit assumptions, and error handling are explicit.
- Risk labels and confirmations are present for write/destructive/admin tools.
- Endpoint-level detail lives in a reference file; the generated skill remains
  short and trigger-focused.
