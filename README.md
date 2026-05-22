# Codex Prompt Templates & Agent Skills

Color-coded Codex prompt templates and Agent Skills for plugin-orchestrated AI
coding workflows, MCP safety, repo intelligence, memory, and automation.

[![Codex](https://img.shields.io/badge/OpenAI%20Codex-111827)](#)
[![Prompt Templates](https://img.shields.io/badge/Prompt%20Templates-06B6D4)](prompt-templates/)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-2563EB)](SKILL_INDEX.md)
[![MCP Safety](https://img.shields.io/badge/MCP%20Safety-DC2626)](skills/mcp-safety-review/SKILL.md)
[![GitHub](https://img.shields.io/badge/GitHub-181717)](#)
[![Vercel](https://img.shields.io/badge/Vercel-000000)](#)
[![Neon](https://img.shields.io/badge/Neon-00E599)](#)
[![Remotion](https://img.shields.io/badge/Remotion-0B84F3)](#)

This is an unofficial, community/local skill pack for Codex. It packages
repeatable engineering workflows as `SKILL.md` folders with shared references
and scripts so Codex can choose better context, inspect repositories faster,
handle MCP/tool risk more carefully, and validate its own skill pack.

## Why Use This

Codex gets more reliable when it has small, task-specific playbooks instead of
one giant instruction file. This repository gives Codex a practical operating
layer for agentic software work:

- choose the right workflow skill before loading a lot of context
- build compact repo briefs, source inventories, and task packs
- audit MCP servers, API-to-tool bridges, skill packs, secrets, and installed
  payload drift before trust expands
- preserve durable project memory and local wiki pages
- route OpenAPI specs into narrow, safer tool-surface plans
- reuse Codex prompt templates for multi-plugin agentic workflows
- track agent runs, costs, traces, validation, and recurring maintenance loops
- validate every skill with deterministic helper scripts

## Color-Coded Prompt Gallery

Start with [PROMPT_GALLERY.md](PROMPT_GALLERY.md) for the GitHub-friendly,
color-coded view of the templates and plugin lanes. The gallery maps each
workflow to badges for GitHub, Vercel, Neon, Browser, Computer Use, Google
Workspace, Slack, Linear, Remotion, MCP, OpenAPI, and Codex Agent Skills.

## Install

From a local checkout of this repository, install the skill pack into Codex:

```bash
scripts/install_to_codex_skills.sh
```

The installer syncs skills into:

```text
~/.codex/skills
```

For a stricter local install that validates first, run:

```bash
make install
```

Restart Codex after installation so the new skills are discovered.

## Start Here

Use the router first:

```text
$codex-supercharge-router Help me choose the right workflow for this repo.
```

Common entry points:

| Task | Skill |
|---|---|
| Choose a workflow | `$codex-supercharge-router` |
| Shrink context before editing | `$low-token-context` |
| Understand a new repository | `$repo-intelligence-brief` |
| Build a local markdown wiki | `$repo-to-wiki` |
| Review MCP/tool/install risk | `$mcp-safety-review` |
| Clean MCP config secrets | `$auto-skill-safety-mcp-secret-guard` |
| Turn OpenAPI into a safer tool plan | `$openapi-to-mcp-skill` |
| Create reusable Codex prompt templates | `$codex-prompt-template-builder` |
| Create or audit skill packs | `$skill-pack-factory`, `$skill-quality-gate` |
| Grade Supercharge edits | `$auto-skill-build-supercharge-feedback-loop` |
| Run pack maintenance | `$auto-skill-ops-supercharge-maintenance-pass` |

See [SKILL_INDEX.md](SKILL_INDEX.md) for the full skill map.

## Useful Workflows

The pack is meant to be useful in the first 10 minutes. Try these:

```text
$repo-intelligence-brief Inspect this repo and give me the smallest valuable build.
```

```text
$mcp-safety-review Review this MCP server before I install or run anything.
```

```text
$openapi-to-mcp-skill Inspect ./openapi.json and design a safe, narrow tool surface.
```

```text
$skill-quality-gate Audit this skill pack before I publish it.
```

```text
$codex-prompt-template-builder Turn this recurring workflow into a reusable
copy/paste Codex prompt template with skill routing, plugin lanes, safety gates,
validation, and expected output.
```

See [EXAMPLES.md](EXAMPLES.md) for more copy/paste workflows and expected
results.

## Prompt Templates

This repository also includes reusable Codex prompt templates in
[prompt-templates/](prompt-templates/). They are designed for workflows that
need more than a one-line prompt: plugin orchestration, repo launches,
full-stack app builds, MCP safety reviews, OpenAPI tool-surface planning,
source research to skills, video production, and weekly operator briefs.

List and validate the template catalog:

```bash
make templates
python3 scripts/prompt_template_catalog.py --table
```

Use `$codex-prompt-template-builder` when creating or adapting new templates.
The template system notes are in
[references/prompt-template-system.md](references/prompt-template-system.md).

## Repository Layout

```text
skills/          Installable Codex Agent Skills
prompt-templates/ Reusable copy/paste Codex prompt templates
references/      Shared source notes, routing boundaries, and long-form guides
scripts/         Deterministic validation, audit, inventory, and install helpers
.codex-plugin/   Codex plugin metadata
.github/         CI and contribution templates
```

The public repository should not include private automation memory, local source
clones, installed copies from `~/.codex/skills`, credentials, or personal logs.

## Validate

Run a lightweight CI-compatible check:

```bash
make ci
```

Validate the prompt template catalog:

```bash
make templates
```

Run the full local maintenance pass:

```bash
make validate
```

Run validation and install sync:

```bash
make install
```

Refresh local feedback status after pack edits:

```bash
make feedback
```

Refresh the exact GitHub visibility evidence used by the release metadata gate:

```bash
make refresh-discovery-radar
```

Before treating the public export as release-ready, check publication metadata
against the dated GitHub evidence:

```bash
make public-readiness
```

The validation path checks skill frontmatter, routing references, helper script
syntax, helper smoke tests, and installed-copy drift after install.

## Discovery

Recommended GitHub repository name:

```text
codex-prompt-templates
```

Recommended GitHub description:

```text
Color-coded Codex prompt templates and Agent Skills for plugin-orchestrated AI coding workflows, MCP safety, repo intelligence, and automation.
```

Recommended topics:

```text
codex-prompt-templates codex-prompts prompt-templates ai-agent-prompts
agent-prompts codex-skills agent-skills agentic-skills ai-agent-skills
openai-codex mcp mcp-prompts ai-agents ai-workflows coding-agents
agentic-workflow skill-md prompt-engineering developer-tools
workflow-automation context-engineering
```

See [DISCOVERY.md](DISCOVERY.md) for the publishing checklist.

Prepare a clean upload copy:

```bash
scripts/prepare_public_repo.sh ../codex-prompt-templates-public
```

Preview or apply a sync into an existing local public git worktree:

```bash
make refresh-discovery-radar
make public-readiness
make public-dry-run
make public-sync
```

## Safety

Treat skills and MCP/tool integrations like code. Review scripts before running
them, keep credentials out of examples, and run `$mcp-safety-review` before
trusting fresh MCP servers, generated tool bridges, package installers, or
account-control automations.

This repository is not affiliated with OpenAI.

## License

MIT. See [LICENSE](LICENSE).
