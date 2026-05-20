# MCP Server Catalog

Use this catalog to pick MCP-related tools without loading every repo.

## Local Reference Repos

| Tool | Use when | Notes |
|---|---|---|
| MCPJam Inspector | Testing/debugging MCP servers, Apps SDK widgets, OAuth, evals | Run locally or hosted; use JSON output for reports |
| roam-code | Codebase graph queries and pre-change checks | Local SQLite index; can expose MCP tools |
| CodeAlive MCP | Hosted GraphRAG codebase context | Requires API key; prefer search/fetch over chat |
| llmwiki | Local research/wiki workspace as MCP server | One workspace per MCP server entry |
| memsearch | Persistent markdown-backed memory | Derived vector index; markdown remains source of truth |
| toolcast | Convert OpenAPI/Swagger into agent tools | Inspect first; avoid running untrusted binaries |

## Safe Integration Sequence

1. Read README and license.
2. Inspect `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, Dockerfiles, and install scripts.
3. Identify transport: stdio, HTTP, SSE, or hosted.
4. Identify auth: none, API key, OAuth, local file access, or cloud account.
5. List tools/resources/prompts before invoking anything.
6. Classify tools as read-only, write, network, shell, filesystem, or credential-sensitive.
7. Test with MCPJam or a client in a disposable workspace.
8. Document the exact config and allowed use cases.

For repeatable CI/release gates, use
`$auto-skill-build-mcp-conformance-harness` and
`references/mcp-conformance-harness.md` instead of ad-hoc inspection notes.

For OpenAPI/Swagger conversion, use `$openapi-to-mcp-skill` and
`references/openapi-tool-surface.md` before running a generated bridge.

## MCP Config Template

Do not paste secrets into config files. Use environment variables.

```json
{
  "mcpServers": {
    "example": {
      "command": "node",
      "args": ["path/to/server.js"],
      "env": {
        "API_KEY": "${API_KEY}"
      }
    }
  }
}
```

## When To Reject A Server

- It requires running a binary or zip with unclear provenance.
- It asks for broad shell, filesystem, browser, messaging, or account-control permissions without a narrow task.
- It has no clear auth boundary for write tools.
- It logs secrets or sends local code to an unknown remote service.
- It exposes destructive tools without confirmation or sandboxing.
