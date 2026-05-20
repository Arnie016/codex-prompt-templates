# External Skill Intake

Purpose: safely evaluate third-party agent skills, prompt packs, slash
commands, and skill catalogues before copying them into Codex Supercharge or
`$HOME/.codex/skills`.

Last reviewed: 2026-05-20.

## Source Evidence

Local sources inspected:

| Source | Evidence | Pattern |
|---|---|---|
| `sources/open-design` at `60bd58a` | `skills/AGENTS.md`, `scripts/seed-curated-design-skills.ts`, README | Skills can be a filterable catalogue with stubs, categories, side files, upstream URLs, and user-imported entries shadowing built-ins. |
| `sources/auto-deep-researcher-24x7` at `23fda25` | README install sections, `install.py`, `skills/auto-experiment/SKILL.md` | Cross-agent installer copies Claude commands, Codex skills, and runtime bundles; skills can launch long-running shell/GPU processes. |
| `sources/memsearch` at `45ac2a2` | README Codex/OpenClaw install sections, `.claude-plugin/marketplace.json` | Plugins may install hooks that capture conversation turns or enable prompt-injection style access. |
| `sources/mcpjam-inspector` at `0859eed` | README skills section, `skills/mcp-inspector/SKILL.md` | A local skill can steer OAuth, credentials files, tool calls, and inspection commands. |
| `sources/roam-code` at `807bd69` | `skills/roam/SKILL.md`, repo snapshot | A skill can require a package install and local project index before use. |

No source installers, package scripts, MCP servers, hooks, or downloaded
binaries were executed during this review.

## Intake Contract

Record this before trusting an external skill pack:

```md
Repo or path:
Remote:
HEAD or date reviewed:
License:
Disk size:
Runtime:
Skill count:
Commands/hooks/installers:
Secrets or account surface:
Code executed:
Import decision:
```

Use `repo_snapshot.sh` for README/manifests/entry-point orientation, then read
only the exact skill, installer, hook, and manifest files that affect the
candidate.

## Risk Classes

| Class | Examples | Default decision |
|---|---|---|
| `prompt-only` | Short `SKILL.md`, no scripts, no side effects | Adapt or copy after license/provenance check |
| `side-files` | References, examples, schemas, templates, assets | Copy only needed files and keep paths stable |
| `commands` | Shell, package manager, browser, network, filesystem writes | Distill first; execute only after review |
| `hooks` | Conversation capture, prompt injection, lifecycle automation | Treat as high-risk until user approves |
| `installer` | Writes to `~/.codex`, `~/.claude`, PATH, services, deps | Inspect source; prefer manual copy over running |
| `account-control` | OAuth, messaging, cloud, payment, browser session | Use dedicated safety review before use |

## Adaptation Rules

- Preserve source URL/path, HEAD/date, license, and execution decision in the
  generated skill or reference.
- Keep only one job per skill. Move catalogues, examples, and upstream notes
  into references.
- Rewrite Claude slash-command assumptions into Codex skill invocation only
  when behavior is actually portable.
- Strip or quarantine hooks, startup automation, and installer side effects
  unless the user explicitly asks to install them.
- Avoid copying large upstream assets or proprietary prompts when a distilled
  checklist is enough.
- Run `quick_validate.py` and `skill_audit.sh` before install sync.

## Red Flags

- Installer overwrites existing local skills without ownership checks.
- Skill body asks the agent to run `curl | sh`, package installs, downloaded
  binaries, or generated shell from untrusted text.
- Hook requests conversation access, prompt-injection access, broad filesystem
  access, or automatic summarization without a clear data boundary.
- Skill examples include API keys, bearer tokens, private keys, or OAuth
  credentials.
- Upstream catalogue stubs omit the actual runnable workflow but imply the
  skill is ready to execute.

## Relationship To Existing Skills

- Use `$auto-skill-safety-external-skill-intake` before importing external
  skill packs, prompt packs, slash commands, or hook-based plugins.
- Use `$skill-pack-factory` after intake when creating first-party skill
  artifacts from approved patterns.
- Use `$skill-quality-gate` for metadata, trigger overlap, context bloat, and
  validation of generated skills.
- Use `$mcp-safety-review` when the source primarily exposes tools, MCP
  servers, OAuth flows, or account-control capabilities.

## Open Questions

- Whether Codex Supercharge should add a deterministic script that inventories
  external `SKILL.md` files and risk keywords. For now, the skill uses `find`,
  `rg`, `repo_snapshot.sh`, and manual review.
- Whether installed-copy drift checks should include third-party provenance
  assertions once external imports become common.
