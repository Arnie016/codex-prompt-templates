# Source Repos

These repos were shallow-cloned into `sources/` on 2026-05-19 as reference material.
Use them for patterns and workflows. Do not copy substantial code unless license and compatibility are checked.

| Local path | Repo | Pattern extracted |
|---|---|---|
| `sources/roam-code` | `Cranot/roam-code` | Local code graph, preflight checks, blast radius, compact agent context |
| `sources/mcpjam-inspector` | `MCPJam/inspector` | MCP probing, debugging, evals, OAuth/conformance, UI inspection |
| `sources/memsearch` | `zilliztech/memsearch` | Markdown-first persistent memory with semantic recall |
| `sources/future-agi` | `future-agi/future-agi` | Agent evals, traces, gateway, guardrails, simulations |
| `sources/auto-deep-researcher-24x7` | `Xiangyue-Zhang/auto-deep-researcher-24x7` | Think/execute/reflect experiment loop with low-cost monitoring |
| `sources/llmwiki` | `lucasastorian/llmwiki` | Local repo/research wiki backed by files and MCP |
| `sources/codealive-mcp` | `CodeAlive-AI/codealive-mcp` | GraphRAG codebase context exposed through MCP |
| `sources/toolcast` | `vishubha111/toolcast` | OpenAPI/Swagger to agent tool/MCP workflow |
| `sources/claudetop` | `kenchjm/claudetop` | Local token/cost/cache dashboard pattern |
| `sources/open-design` | `nexu-io/open-design` | OpenDesign UI design systems, craft rules, and SaaS-inspired visual references |

Large but relevant repo not cloned to control disk usage:

| Repo | Pattern to borrow |
|---|---|
| `IBM/mcp-context-forge` | MCP gateway, registry, federation, guardrails, unified endpoint |

Safety notes:

- Treat fresh repos as untrusted until reviewed.
- Prefer reading README, manifests, and docs before running install scripts.
- Avoid executing downloaded binaries or raw zip payloads from READMEs.
- Prefer shallow clones and remove unused source clones after extracting patterns.

<!-- BEGIN SOURCES INVENTORY -->

## Sources inventory (auto-generated)

- Scanned (UTC): `2026-05-19T23:10:55Z`
- Sources dir: `sources`

| Local path | Remote | Repo | HEAD | Commit (UTC) | Size | License file |
|---|---|---|---:|---:|---:|---|
| `sources/auto-deep-researcher-24x7` | `https://github.com/Xiangyue-Zhang/auto-deep-researcher-24x7.git` | `Xiangyue-Zhang/auto-deep-researcher-24x7` | `23fda25` | `2026-04-22T18:29:52+08:00` | `25M` | `LICENSE` |
| `sources/claudetop` | `https://github.com/kenchjm/claudetop.git` | `kenchjm/claudetop` | `36903dc` | `2026-05-19T02:51:04+07:00` | `1.6M` | `LICENSE` |
| `sources/codealive-mcp` | `https://github.com/CodeAlive-AI/codealive-mcp.git` | `CodeAlive-AI/codealive-mcp` | `339b11d` | `2026-05-15T20:23:03+05:00` | `1.2M` | `LICENSE` |
| `sources/future-agi` | `https://github.com/future-agi/future-agi.git` | `future-agi/future-agi` | `a07f982` | `2026-05-18T23:44:48+05:30` | `195M` | `LICENSE` |
| `sources/llmwiki` | `https://github.com/lucasastorian/llmwiki.git` | `lucasastorian/llmwiki` | `0836b2e` | `2026-05-13T21:20:55-04:00` | `4.9M` | `LICENSE` |
| `sources/mcpjam-inspector` | `https://github.com/MCPJam/inspector.git` | `MCPJam/inspector` | `0859eed` | `2026-05-18T13:04:44-07:00` | `89M` | `LICENSE` |
| `sources/memsearch` | `https://github.com/zilliztech/memsearch.git` | `zilliztech/memsearch` | `45ac2a2` | `2026-05-18T16:05:26+08:00` | `8.8M` | `LICENSE` |
| `sources/open-design` | `https://github.com/nexu-io/open-design.git` | `nexu-io/open-design` | `60bd58a` | `2026-05-19T23:59:48+08:00` | `336M` | `LICENSE` |
| `sources/roam-code` | `https://github.com/Cranot/roam-code.git` | `Cranot/roam-code` | `807bd69` | `2026-05-18T22:59:59+03:00` | `60M` | `LICENSE` |
| `sources/toolcast` | `https://github.com/vishubha111/toolcast.git` | `vishubha111/toolcast` | `18b5d90` | `2026-05-19T01:32:11+05:30` | `2.9M` | `LICENSE` |

Notes: inventory is metadata-only; do not treat it as a trust signal. Run `$sandbox-source-intake` and `$mcp-safety-review` before executing code from new repos.

<!-- END SOURCES INVENTORY -->
