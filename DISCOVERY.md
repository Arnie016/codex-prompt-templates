# Discovery Playbook

Purpose: make `codex-agent-skills` useful enough to earn stars and structured
enough for GitHub, search engines, ChatGPT, Gemini, agent-skill directories, and
OSSInsight-style trend pages to understand it.

## Positioning

Use this public title:

```text
Codex Agent Skills
```

Use this short description everywhere:

```text
Agent Skills for OpenAI Codex: workflow automation, MCP safety, repo intelligence, memory, and AI coding-agent ops.
```

Use this longer description in marketplace submissions:

```text
Codex Agent Skills is an unofficial SKILL.md skill pack for OpenAI Codex. It adds reusable workflows for agentic software engineering: low-token context, repo intelligence, MCP and API-to-tool safety, prompt templates, skill-pack creation, source research, durable memory, run ledgers, and validation gates.
```

Avoid claiming official OpenAI ownership. Use "for OpenAI Codex" or "compatible
with Codex" rather than "OpenAI's" or "official".

## GitHub Settings

Repository name:

```text
codex-agent-skills
```

Homepage: point to the GitHub repo until a docs site exists.

Topics:

```text
codex-skills
agent-skills
agentic-skills
ai-agent-skills
codex-cli
openai-codex
mcp
ai-agents
ai-workflows
coding-agents
agentic-workflow
skill-md
developer-tools
workflow-automation
context-engineering
```

Enable:

- Issues
- Discussions
- GitHub Actions
- Dependabot alerts if public
- Secret scanning if available

## README Requirements

The first screen should answer:

- what this is: an unofficial Codex Agent Skills pack
- who it is for: developers using Codex, Claude Code, Cursor, Gemini CLI, or
  other SKILL.md-compatible agent workflows
- what it does: workflow routing, MCP safety, repo intelligence, memory,
  OpenAPI tool-surface planning, reusable prompt templates, validation
- how to install: clone, `make install`, restart Codex
- why it is safer: safety review, secret guard, deterministic audits

Use the exact phrases `Agent Skills`, `Codex skills`, `OpenAI Codex`, `MCP`,
`AI coding agents`, `SKILL.md`, `agentic workflow`, `Codex prompt templates`,
and `prompt pack` naturally in the README. These are discovery terms, not
decoration.

## Useful First

A discoverable repo that is not useful will not hold attention. Keep the first
release focused on workflows that solve immediate pain:

1. Router skill that picks the correct workflow.
2. Repo intelligence brief for onboarding.
3. Low-token context pack for large repos.
4. MCP safety review and secret guard.
5. OpenAPI surface audit before generated tools.
6. Skill quality gate and CI validation.
7. Install script plus drift check.
8. Prompt templates that turn repeated multi-plugin workflows into copy/paste
   Codex operating briefs.

Do not lead with every experimental skill. Lead with the workflows a new user
can run in the first 10 minutes.

## Directory And Marketplace Checklist

Submit only after README, install, and CI are working:

- GitHub topics above
- Agent Skills directories that accept public GitHub repos
- Codex/agent-skill community posts with one concrete workflow demo
- README examples that show before/after outcomes, not abstract claims

Candidate marketplace/category phrases:

- Agent Skills
- Codex Skills
- Codex Prompt Templates
- Prompt Pack
- AI Coding Agents
- MCP Safety
- Developer Tools
- Workflow Automation
- Context Engineering

## Evidence To Add Over Time

Add social proof only when real:

- stars, forks, and installs
- CI pass badge
- screenshots of Codex discovering the skills
- short demos: repo brief, MCP safety review, OpenAPI audit
- changelog entries with dates

Avoid unverified claims such as "best", "largest", "official", or inflated
token-savings numbers.

Refresh `references/github-discovery-radar.md` before using dated GitHub trend,
topic, stars, forks, public-repo visibility, or marketplace-discovery claims:

```bash
make refresh-discovery-radar
```

## Release Shape

Recommended first public release:

```text
v0.1.0 - Codex Agent Skills
```

Release notes:

- 31 Codex skills
- shared references and helper scripts
- install sync to `~/.codex/skills`
- skill audit, discovery audit, helper validation, installed-drift check
- unofficial/community pack disclaimer

## Public Scrub

Before publishing:

- remove `sources/` clones
- remove automation memory and private logs
- remove `__pycache__/`, `.pyc`, generated reports, temp files
- verify the MIT license is acceptable for this release
- replace placeholder GitHub URLs
- do not add live README clone commands until the GitHub repo URL is visible
  and `references/github-discovery-radar.md` has been refreshed with
  `make refresh-discovery-radar`
- run `make public-readiness`; it should pass only after manifest/public
  metadata URLs point to a GitHub repo that is visible through refreshed
  evidence
- confirm no API keys, local tokens, personal email addresses, or private paths
  are present
- run `make ci` and `make validate`
- refresh `references/github-discovery-radar.md` if any public claim depends on
  current GitHub evidence

Use the helper:

```bash
scripts/prepare_public_repo.sh ../codex-agent-skills-public
```

Then inspect the generated copy before upload.

For an existing local public git worktree, preview first and apply only after
the dry run looks right:

```bash
make refresh-discovery-radar
make public-dry-run
make public-sync
```
