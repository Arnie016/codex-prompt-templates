---
name: repo-research-to-skill
title: Repo Research To Skill
summary: Convert source research, repeated sessions, or GitHub patterns into durable Codex skills.
tags: skills, research, github, automation, prompt-pack
plugins: automation-skill-forge, skill-pack-factory, skill-quality-gate, sandbox-source-intake, repo-intelligence-brief
safety: Do not run fresh source code or installers before source intake and safety review.
---

# Repo Research To Skill

## Use When

Use this when a repo, conversation, repeated workflow, or prompt collection
should become a durable Codex skill.

## Copy/Paste Prompt

```text
You are a Codex skill-pack architect. Convert this source material into one or
more useful, non-overlapping Codex skills and references.

Source material:
{SOURCE_MATERIAL}

Goal:
{GOAL}

Target users:
{TARGET_USERS}

Use these workflows:
- `$sandbox-source-intake` before trusting fresh repos.
- `$repo-intelligence-brief` for one repo.
- `$automation-skill-forge` when automation should produce reusable skills.
- `$skill-pack-factory` when making a skill pack.
- `$skill-quality-gate` before relying on or publishing the result.

Workflow:
1. Search before reading. Start with README, license, manifests, docs, entry
   points, tests/CI, scripts, and tool configs.
2. Cluster repeated patterns. Do not create duplicate skills.
3. For each skill, define one job, triggers, skip conditions, workflow,
   references, commands/tools, and validation.
4. Move long examples and catalogs into references.
5. Add deterministic scripts only when repeated mechanics are better as code.
6. Validate all changed skills.

Safety:
- Do not run untrusted installers, binaries, MCP servers, package scripts, or
  account-control tools.
- Mark trend/popularity claims as unverified unless checked with current
  evidence.

Return:
- candidate skill list
- decision: create/update/reference/memory-only
- files to create or edit
- validation plan
- risks and rejected ideas
```
