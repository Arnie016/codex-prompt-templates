# Color-Coded Codex Prompt Gallery

Recommended repo name:

```text
codex-prompt-templates
```

Use this as the public front door for the prompt pack. It gives GitHub readers,
search engines, ChatGPT, Gemini, and agent-skill directories a fast map of what
the repository contains.

## Capability Colors

| Lane | Badges | Use For |
|---|---|---|
| Core Codex | ![OpenAI Codex](https://img.shields.io/badge/OpenAI%20Codex-111827) ![Prompt Templates](https://img.shields.io/badge/Prompt%20Templates-06B6D4) ![Agent Skills](https://img.shields.io/badge/Agent%20Skills-2563EB) | Prompt packs, SKILL.md workflows, routing, validation |
| App Build | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Vercel](https://img.shields.io/badge/Vercel-000000) ![Neon](https://img.shields.io/badge/Neon-00E599) ![AI Gateway](https://img.shields.io/badge/AI%20Gateway-7C3AED) | Repos, deployment, databases, AI features |
| Human UI | ![Browser](https://img.shields.io/badge/Browser-1D4ED8) ![Computer Use](https://img.shields.io/badge/Computer%20Use-6366F1) | Screenshots, local UI checks, human-interface workflows |
| Documents | ![Documents](https://img.shields.io/badge/Documents-2563EB) ![Spreadsheets](https://img.shields.io/badge/Spreadsheets-16A34A) ![Presentations](https://img.shields.io/badge/Presentations-D97706) | Reports, tables, decks, structured deliverables |
| Admin Ops | ![Gmail](https://img.shields.io/badge/Gmail-EA4335) ![Calendar](https://img.shields.io/badge/Calendar-4285F4) ![Slack](https://img.shields.io/badge/Slack-4A154B) ![Linear](https://img.shields.io/badge/Linear-5E6AD2) ![Google Drive](https://img.shields.io/badge/Google%20Drive-0F9D58) | Inbox, schedule, tasks, docs, team context |
| Media | ![Remotion](https://img.shields.io/badge/Remotion-0B84F3) ![YouTube](https://img.shields.io/badge/YouTube-FF0000) ![Diagrams](https://img.shields.io/badge/Diagrams-6965DB) ![Readwise](https://img.shields.io/badge/Readwise-F59E0B) | Video production, research, diagrams, transcripts, assets |
| Tool Safety | ![MCP](https://img.shields.io/badge/MCP-FF6B35) ![OpenAPI](https://img.shields.io/badge/OpenAPI-85EA2D) ![Safety](https://img.shields.io/badge/Safety-DC2626) | MCP review, API-to-tool planning, secret and install safety |

## Template Gallery

| Template | Plugin Lanes | Best First Prompt |
|---|---|---|
| [Plugin-Orchestrated Codex Workbench](prompt-templates/plugin-orchestrated-workbench.md) | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Browser](https://img.shields.io/badge/Browser-1D4ED8) ![Google Drive](https://img.shields.io/badge/Google%20Drive-0F9D58) ![Remotion](https://img.shields.io/badge/Remotion-0B84F3) | "Use the right plugin lane for this task and validate the result." |
| [Agentic Full-Stack App Builder](prompt-templates/agentic-app-builder.md) | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Vercel](https://img.shields.io/badge/Vercel-000000) ![Neon](https://img.shields.io/badge/Neon-00E599) ![AI Gateway](https://img.shields.io/badge/AI%20Gateway-7C3AED) | "Build this app with database, hosting, AI features, tests, and deploy gates." |
| [GitHub Repo Launch Pack](prompt-templates/github-repo-launch.md) | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Prompt Templates](https://img.shields.io/badge/Prompt%20Templates-06B6D4) ![Agent Skills](https://img.shields.io/badge/Agent%20Skills-2563EB) | "Package this local project into a useful, discoverable GitHub repo." |
| [MCP Safety Integration Review](prompt-templates/mcp-safety-integration.md) | ![MCP](https://img.shields.io/badge/MCP-FF6B35) ![Safety](https://img.shields.io/badge/Safety-DC2626) | "Review this MCP server before install, execution, or account access." |
| [OpenAPI To Agent Tool Surface](prompt-templates/openapi-tool-surface.md) | ![OpenAPI](https://img.shields.io/badge/OpenAPI-85EA2D) ![MCP](https://img.shields.io/badge/MCP-FF6B35) ![Safety](https://img.shields.io/badge/Safety-DC2626) | "Turn this API spec into a narrow, safer agent tool plan." |
| [Repo Research To Skill](prompt-templates/repo-research-to-skill.md) | ![GitHub](https://img.shields.io/badge/GitHub-181717) ![Agent Skills](https://img.shields.io/badge/Agent%20Skills-2563EB) | "Convert this source research into a durable Codex skill." |
| [Video Research And Production Operator](prompt-templates/video-research-production.md) | ![Remotion](https://img.shields.io/badge/Remotion-0B84F3) ![YouTube](https://img.shields.io/badge/YouTube-FF0000) ![Diagrams](https://img.shields.io/badge/Diagrams-6965DB) | "Coordinate research, assets, diagrams, scripts, and motion graphics." |
| [Weekly Operator Brief](prompt-templates/weekly-operator-brief.md) | ![Gmail](https://img.shields.io/badge/Gmail-EA4335) ![Calendar](https://img.shields.io/badge/Calendar-4285F4) ![Linear](https://img.shields.io/badge/Linear-5E6AD2) ![Google Drive](https://img.shields.io/badge/Google%20Drive-0F9D58) | "Turn my week of email, calendar, docs, tasks, and repos into a focused plan." |

The workbench template includes a plain-text color map inside the copy/paste
prompt itself. The Markdown badges above are for GitHub display; the inline map
is what survives inside an agent prompt box.

## Copy/Paste Launch Snippet

```text
This repo is a color-coded Codex prompt template pack for plugin-orchestrated
AI coding workflows. It includes reusable prompt templates and Agent Skills for
OpenAI Codex, MCP safety, GitHub repo launches, full-stack app builds, OpenAPI
tool planning, video production, and weekly operator workflows.
```

## Naming Rationale

`codex-prompt-templates` is the recommended GitHub repo name because it is:

- exact-match for "Codex prompt templates"
- short enough to remember
- clearer than "agentic" for broad search
- broad enough to include plugin prompts, prompt packs, and Agent Skills
- less saturated than `codex-agent-skills` based on the current GitHub
  repository-name search checked on 2026-05-22

Recheck the name and public repo visibility after upload:

```bash
make refresh-discovery-radar
make public-readiness
```
