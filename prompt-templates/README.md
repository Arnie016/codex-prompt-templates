# Prompt Templates

Reusable Codex prompt templates for agentic workflows. These are designed to be
copied into Codex, customized through placeholders, and converted into skills
when a workflow becomes repeated.

See the top-level [color-coded prompt gallery](../PROMPT_GALLERY.md) for
GitHub-ready plugin badges and capability lanes.

The [`plugin-orchestrated-workbench.md`](plugin-orchestrated-workbench.md)
template also includes an inline color map inside the copy/paste prompt, so the
capability legend survives when users paste it into Codex, ChatGPT, Gemini, or
another agent client.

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

| Template | Use When | Plugin Lanes |
|---|---|---|
| [`agentic-app-builder.md`](agentic-app-builder.md) | Build or ship a full-stack app using database, hosting, GitHub, AI features, and validation. | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Vercel](https://img.shields.io/badge/Vercel-000000) ![Neon](https://img.shields.io/badge/Neon-00E599) |
| [`plugin-orchestrated-workbench.md`](plugin-orchestrated-workbench.md) | Tell Codex which plugins/connectors/skills to use for apps, documents, admin, media, and research. | ![Browser](https://img.shields.io/badge/Browser-1D4ED8) ![Computer Use](https://img.shields.io/badge/Computer%20Use-6366F1) ![Google Drive](https://img.shields.io/badge/Google%20Drive-0F9D58) |
| [`github-repo-launch.md`](github-repo-launch.md) | Turn a local project into a discoverable GitHub repository. | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Skills](https://img.shields.io/badge/Agent%20Skills-2563EB) |
| [`mcp-safety-integration.md`](mcp-safety-integration.md) | Safely inspect MCP servers, configs, tools, and install paths. | ![MCP](https://img.shields.io/badge/MCP-FF6B35) ![Safety](https://img.shields.io/badge/Safety-DC2626) |
| [`openapi-tool-surface.md`](openapi-tool-surface.md) | Convert an OpenAPI spec into a small, safer agent tool plan. | ![OpenAPI](https://img.shields.io/badge/OpenAPI-85EA2D) ![MCP](https://img.shields.io/badge/MCP-FF6B35) |
| [`repo-research-to-skill.md`](repo-research-to-skill.md) | Convert source research or repeated work into a durable Codex skill. | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Agent Skills](https://img.shields.io/badge/Agent%20Skills-2563EB) |
| [`video-research-production.md`](video-research-production.md) | Coordinate research, video assets, diagrams, transcripts, and production outputs. | ![Remotion](https://img.shields.io/badge/Remotion-0B84F3) ![YouTube](https://img.shields.io/badge/YouTube-FF0000) ![Diagrams](https://img.shields.io/badge/Diagrams-6965DB) |
| [`weekly-operator-brief.md`](weekly-operator-brief.md) | Use email/calendar/tasks/docs context to produce an operator-style work plan. | ![Gmail](https://img.shields.io/badge/Gmail-EA4335) ![Calendar](https://img.shields.io/badge/Calendar-4285F4) ![Linear](https://img.shields.io/badge/Linear-5E6AD2) |

## Turning Templates Into Skills

Use `$codex-prompt-template-builder` when a template needs to become a reusable
skill. Move broad examples here, keep `SKILL.md` short, and validate with
`$skill-quality-gate`.
