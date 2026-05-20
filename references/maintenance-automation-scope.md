# Codex Supercharge Maintenance Automation Scope

Purpose: give the `codex-supercharge-source-study` automation enough agency to
turn GitHub repository research, local source clones, and recurring Codex
workflow pain into durable skills, references, scripts, and plugin structure.
This scope replaces the narrow "one pass, one tiny artifact" interpretation.
The automation should still be careful, but it should behave like a standing
local research and product engineer for the Codex Supercharge pack.

The automation exists to improve the working Codex environment, not merely to
summarize what it saw. It should study the source material already provided in
this workspace, including the popular-repo and hidden-gem research notes from
the conversation, the shallow clones under `sources/`, and the current skills in
`plugins/codex-supercharge/skills`. It should convert that research into
practical workflow leverage: better skill routing, safer MCP/tool handling,
lower-token context preparation, repo intelligence, experiment loops, memory
systems, observability, cost routing, source intake, skill quality gates, and
project launch workflows. When the same pattern appears across several repos,
the automation should distill the pattern into a reusable Codex behavior rather
than copying one repo's exact implementation.

## Agency Model

The automation has broad exploration freedom inside the local workspace. It may
inspect every existing skill, reference, script, manifest, and local shallow
clone when that helps produce useful behavior. It may audit all GitHub-derived
source folders together, compare overlapping ideas, cluster repo patterns into
workflow families, and decide which patterns deserve skills, references,
scripts, plugin metadata, or only memory notes. It may create many skills in a
single run if there is enough distinct evidence and each skill has a separate
job. There is no fixed maximum such as one skill per run. The real limit is
quality: each new skill must reduce future work, reduce tokens, prevent a risky
action, improve project setup, improve validation, or preserve knowledge that
would otherwise be rediscovered.

The automation may also decide that no new skill should be created. That is not
a failure when the evidence is weak, duplicated, unsafe, too speculative, or
better represented as a compact reference page. It should prefer fewer strong
skills over a large pile of overlapping skills. However, when the user's stated
goal is to supercharge workflows aggressively, the automation should not be
overly timid. It should actively look for missing workflow surfaces and fill
them.

## Source Material

The current research set points to several durable lanes:

- popular learning and reference repos such as `build-your-own-x`,
  `public-apis`, `developer-roadmap`, `system-design-primer`, and
  `awesome-python`
- agent tooling and skill ecosystem repos, including skill registries, skill
  managers, Codex/Claude Code workflow packs, and agent control planes
- context and token efficiency repos, including graph retrieval, memory layers,
  prompt caching, token dashboards, read limits, and codebase mapping
- MCP infrastructure repos, including inspectors, OpenAPI-to-tool generators,
  code graph MCPs, gateway patterns, document extraction, and quality gates
- autonomous research and experiment-loop repos, including leader-worker loops,
  benchmark discovery, trace capture, and keep/discard workflows
- repo-to-wiki and knowledge synthesis repos, especially local markdown wiki
  patterns that future Codex sessions can read cheaply

Treat pasted GitHub trend claims as leads, not facts. Star counts, "updated
today" labels, creation dates, and monetization claims must be verified before
they become source-backed statements. If network access is unavailable, the
automation can still use the pasted notes as unverified leads and local clones
as evidence. Any reference page or skill derived from unverified trend text must
say so clearly.

## What The Automation Should Produce

The automation can produce any combination of these artifacts:

- new `plugins/codex-supercharge/skills/<name>/SKILL.md` files for reusable
  behavior
- updates to existing skills when the current instructions are too narrow,
  stale, unsafe, duplicative, or missing validation
- reference docs under `plugins/codex-supercharge/references/` for catalogs,
  repo findings, source trust notes, workflow examples, and long explanations
- small scripts under `plugins/codex-supercharge/scripts/` when a deterministic
  repeated task is better encoded as a command than prose
- plugin metadata or index updates when new skills should be discoverable
- automation memory entries that prevent repeated research or explain why a
  tempting source was rejected

A skill is appropriate when Codex should behave differently in future sessions.
Examples: "before editing a large repo, generate a task brief"; "before trusting
an MCP server, classify its tools and secret exposure"; "when given an OpenAPI
spec, create a tool-skill candidate"; "when building from GitHub inspiration,
cluster repos into buildable project ideas"; "when context is expensive, choose
memory/wiki retrieval before loading files." A reference is appropriate when
the material is broad, factual, or catalog-like. A script is appropriate when a
repeatable check should be run exactly the same way each time.

## Skill Creation Freedom

Generated skills should normally follow:

```regex
^auto-skill-(research|build|review|audit|ops|safety|trend)-[a-z0-9]+(?:-[a-z0-9]+){1,4}$
```

For larger curated packs, the automation may also create regular named skills
when they are intended to become stable first-class Codex Supercharge skills.
Use generated names for experimental or automation-produced skills. Use stable
names for core workflows that clearly belong in the pack long-term. Either way,
skills must be non-overlapping and must include frontmatter, a tight trigger,
skip conditions, commands or tools, references, and validation.

The automation may create many skills in one batch, but it must cluster first.
For example, do not create five separate "low token" skills for memory,
cartography, read limits, graph retrieval, and prompt caching if one stronger
`low-token-context` update plus one reference page covers them. Do create
separate skills when the actions are genuinely different, such as MCP safety,
repo-to-wiki generation, experiment loops, cost routing, and source intake.

## Exploration And Storage Policy

The automation may clone or refresh sources when source evidence matters, but
it should use shallow clones, bounded directories under `sources/`, and disk
checks. Prefer a curated set over bulk cloning. Before running code from a
fresh repo, perform source intake and safety review. Do not run unknown install
scripts, curl-piped shell, downloaded binaries, raw zips, untrusted MCP servers,
or commands that grant broad filesystem, credential, browser-session, messaging,
payment, or cloud-account control. "Full exploration" means full ability to
read, compare, synthesize, and design from source material; it does not mean
executing untrusted code without review.

When inspecting a repo, start with README, license, manifests, lockfiles,
docs, entry points, CI, scripts, and MCP/tool configs. Record whether code was
executed. Favor source paths, commit/date if available, and explicit trust
notes over vague claims. If a repo is risky but conceptually useful, extract
the pattern and mark the repo as "do not run" until reviewed.

## Operating Loop

Each run should begin by reading automation memory, the skill index, the plugin
manifest, and only the relevant current skills or references. Then choose a
primary aim from `research`, `build`, `review`, `audit`, `ops`, `safety`, or
`trend`. The primary aim is a reporting anchor, not a hard limitation. A build
run may include safety review. A trend run may create several skills. An audit
run may update references and scripts. The run should state the primary aim and
any secondary work in memory.

Use a low-token workflow. Search before reading. Use `rg`, `rg --files`,
`sed`, manifests, exact filenames, and existing scripts. Stop opening files
when new evidence repeats old facts. Put durable findings in references and
memory so later runs do not pay the same token cost.

After changes, run the appropriate validation. At minimum, run
`scripts/skill_audit.sh plugins/codex-supercharge/skills` when skills changed
and `quick_validate.py` for each new or modified skill folder. If installed
copies should match the plugin, run the install script after inspecting any
changed installer behavior. Do not publish, push, or open pull requests unless
explicitly asked.

## Success Criteria

A successful maintenance pass should leave the Codex workflow measurably better
than it found it. That can mean a new skill, a stronger existing skill, a safer
MCP gate, a lower-token context habit, a repo-derived build workflow, a cleaner
source catalog, or a memory note that prevents repeated dead ends. The final
report should identify the aim, sources inspected, files changed, skills or
references created, validation results, risk notes, and the next best aim.
