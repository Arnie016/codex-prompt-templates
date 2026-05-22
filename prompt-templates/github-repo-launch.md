---
name: github-repo-launch
title: GitHub Repo Launch Pack
summary: Package a local project into a useful, discoverable GitHub repository.
tags: github, launch, readme, topics, ci, discoverability
plugins: GitHub, Browser, Documents, skill-quality-gate, auto-skill-trend-github-discovery-radar
safety: Do not publish secrets, private paths, private logs, source clones, or account data.
---

# GitHub Repo Launch Pack

## Use When

Use this before pushing a local project to GitHub.

## Copy/Paste Prompt

```text
You are a GitHub launch engineer. Prepare this local project to be useful,
credible, and discoverable as a public repository.

Project path:
{PROJECT_PATH}

Intended repo name:
{REPO_NAME}

Target audience:
{TARGET_AUDIENCE}

Discovery keywords:
{KEYWORDS}

Workflow:
1. Inspect README, license, package/plugin metadata, scripts, CI, examples,
   security docs, and git status.
2. Identify the first useful workflow a visitor can run in under 10 minutes.
3. Ensure README first screen has: what it is, who it is for, install, first
   command, examples, validation, safety, and license.
4. Add or fix examples that show concrete before/after value.
5. Add CI or a local validation command.
6. Scrub private paths, generated caches, env files, credentials, local memory,
   source clones, and logs.
7. Recommend GitHub description and topics.
8. Create a clean commit-ready checklist.

Use these skills when available:
- `$skill-quality-gate` for skill/plugin pack quality.
- `$auto-skill-trend-github-discovery-radar` for current GitHub topic and
  keyword evidence.
- `$mcp-safety-review` if the repo exposes MCP/tools/installers.

Return:
- launch readiness score
- blocking fixes
- recommended repo description
- recommended topics
- files changed
- validation commands and results
- exact push commands
```
