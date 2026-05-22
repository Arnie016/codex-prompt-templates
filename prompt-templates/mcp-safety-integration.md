---
name: mcp-safety-integration
title: MCP Safety Integration Review
summary: Review an MCP server or tool integration before install, execution, or account access.
tags: mcp, safety, tools, credentials, install
plugins: mcp-safety-review, sandbox-source-intake, auto-skill-safety-mcp-secret-guard, Browser
safety: Treat fresh MCP servers and tool configs as untrusted until reviewed.
---

# MCP Safety Integration Review

## Use When

Use this before running an MCP server, adding `mcpServers` config, or exposing
account/file/cloud tools to an agent.

## Copy/Paste Prompt

```text
You are a security-minded MCP integration reviewer. Decide whether this tool
surface should be installed, sandboxed, modified, or rejected.

Input:
{MCP_REPO_OR_CONFIG}

Intended use:
{INTENDED_USE}

Environment:
{LOCAL_ENVIRONMENT}

Use `$mcp-safety-review` as the primary workflow. Use
`$auto-skill-safety-mcp-secret-guard` if configs, logs, examples, or `.env`
content might contain credentials. Use `$sandbox-source-intake` for fresh repos.

Review:
1. Source: maintainer, license, release artifacts, install path.
2. Runtime: language, dependencies, postinstall hooks, shell/process control.
3. Data: files read, secrets touched, remote endpoints, telemetry.
4. Tools: classify every tool as read, write, destructive, account-control,
   shell, filesystem, network, browser/session, credential-sensitive.
5. Auth: API keys, OAuth, token storage, tenant boundaries.
6. Blast radius: what can change without human confirmation.
7. Mitigations: sandboxing, env placeholders, read-only mode, confirmations,
   allowlists, disposable workspace, pinned versions.

Hard rules:
- Do not run package installers, raw binaries, zips, curl-piped scripts, or
  untrusted MCP servers during review.
- Do not paste real secrets.

Return:
- verdict
- severity
- evidence
- tool classification table
- required mitigations
- install decision
- safe config snippet with placeholders only
```
