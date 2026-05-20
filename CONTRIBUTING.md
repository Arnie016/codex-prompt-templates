# Contributing

This repository is a Codex Agent Skills pack. Contributions should make Codex
more reliable, safer, or cheaper to run in real software-engineering workflows.

## Quality Bar

A skill is worth adding only when it changes future agent behavior in a useful
way:

- chooses better files or tools
- reduces repeated context loading
- prevents unsafe MCP/tool or credential behavior
- preserves durable project knowledge
- turns a repeated workflow into a checklist
- makes validation more reliable

Prefer updating an existing skill over adding a near-duplicate.

## Skill Requirements

Every skill must include:

- frontmatter `name` and `description`
- clear trigger language
- skip conditions
- workflow steps
- commands or tools when relevant
- references for long explanations
- validation steps

Keep `SKILL.md` compact. Move catalogs, examples, source notes, and long
background material into `references/`.

## Validation

Run before opening a pull request:

```bash
make ci
```

Run the full local validation pass when changing skills, references, scripts, or
plugin routing:

```bash
make validate
```

If you changed install behavior, run:

```bash
make install
```

## Safety Rules

Do not add skills that silently run package installers, raw binaries,
curl-piped shell scripts, untrusted MCP servers, credential-harvesting tools,
browser/session extractors, payment actions, or broad cloud/messaging
automations.

If a workflow needs those surfaces, route it through `$mcp-safety-review` and
require explicit user approval before execution.
