# Prompt Templates

Reusable Codex prompt templates for agentic workflows. These are designed to be
copied into Codex, customized through placeholders, and converted into skills
when a workflow becomes repeated.

Run the catalog:

```bash
make templates
python3 scripts/prompt_template_catalog.py --table
```

Validate template metadata:

```bash
python3 scripts/prompt_template_catalog.py --validate
```

## Catalog

| Template | Use When |
|---|---|
| [`agentic-app-builder.md`](agentic-app-builder.md) | Build or ship a full-stack app using database, hosting, GitHub, AI features, and validation. |
| [`plugin-orchestrated-workbench.md`](plugin-orchestrated-workbench.md) | Tell Codex which plugins/connectors/skills to use for apps, documents, admin, media, and research. |
| [`github-repo-launch.md`](github-repo-launch.md) | Turn a local project into a discoverable GitHub repository. |
| [`mcp-safety-integration.md`](mcp-safety-integration.md) | Safely inspect MCP servers, configs, tools, and install paths. |
| [`openapi-tool-surface.md`](openapi-tool-surface.md) | Convert an OpenAPI spec into a small, safer agent tool plan. |
| [`repo-research-to-skill.md`](repo-research-to-skill.md) | Convert source research or repeated work into a durable Codex skill. |
| [`video-research-production.md`](video-research-production.md) | Coordinate research, video assets, diagrams, transcripts, and production outputs. |
| [`weekly-operator-brief.md`](weekly-operator-brief.md) | Use email/calendar/tasks/docs context to produce an operator-style work plan. |

## Turning Templates Into Skills

Use `$codex-prompt-template-builder` when a template needs to become a reusable
skill. Move broad examples here, keep `SKILL.md` short, and validate with
`$skill-quality-gate`.
