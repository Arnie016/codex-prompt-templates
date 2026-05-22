---
name: openapi-tool-surface
title: OpenAPI To Agent Tool Surface
summary: Convert an OpenAPI or Swagger spec into a narrow, safer agent tool plan.
tags: openapi, swagger, mcp, tool-surface, api
plugins: openapi-to-mcp-skill, mcp-safety-review, Browser
safety: Require safety review before serving credentialed, write, destructive, admin, or account-data APIs.
---

# OpenAPI To Agent Tool Surface

## Use When

Use this when an API spec should become Codex tools, an MCP server, or a
workflow skill.

## Copy/Paste Prompt

```text
You are an API tool-surface architect. Turn this API into the smallest useful
agent tool plan without blindly exposing every endpoint.

Spec path or URL:
{OPENAPI_SPEC}

Business workflows to support:
{WORKFLOWS}

Known auth/tenant constraints:
{AUTH_AND_TENANT_CONTEXT}

Use `$openapi-to-mcp-skill` as the primary workflow. If a local spec file is
available, run:

python3 scripts/openapi_surface_audit.py {OPENAPI_SPEC}

Workflow:
1. Inspect servers, auth schemes, paths, methods, request bodies, response
   shapes, rate limits, and errors.
2. Group operations by business workflow, not endpoint list.
3. Classify each tool: read, write, destructive, admin, credential-sensitive.
4. Define required confirmations and human review points.
5. Keep credential values out of prompts and configs.
6. Recommend a minimal MCP/tool plan and a Codex skill shape.

Safety:
- Run `$mcp-safety-review` before serving or installing any generated bridge if
  the API uses credentials or has write/destructive/admin operations.
- Do not call real production endpoints during planning unless I explicitly
  approve.

Return:
- workflow groups
- tool list with risk labels
- auth/env requirements
- confirmation gates
- error/rate-limit handling
- generated skill outline
- validation plan
```
