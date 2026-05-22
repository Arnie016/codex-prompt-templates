# Examples

These examples show the useful first-run workflows this pack should be judged
on. They are written as prompts you can paste into Codex after installing the
skills.

## 1. Start A New Repo Without Loading Everything

```text
$codex-supercharge-router I just opened this repository. Choose the best
workflow, avoid loading unnecessary files, and tell me the first useful checks.
```

Expected result:

- Codex routes to `$workflow-launchpad` or `$repo-intelligence-brief`.
- It reads README/manifests/entry points before deep source.
- It produces a compact task plan instead of dumping a broad file summary.

## 2. Build A Low-Token Task Pack

```text
$low-token-context Prepare a compact task pack for fixing the checkout bug in
this repo. Search first, list only the files that matter, and avoid noisy logs.
```

Expected result:

- A small evidence list.
- A focused file set.
- Clear next command/test suggestions.
- Explicit skipped context.

## 3. Review A Fresh MCP Server Before Trusting It

```text
$mcp-safety-review Review this MCP server repository before I install or run
anything. Classify every tool by read/write/destructive/account-control risk.
```

Expected result:

- Source/runtime/data/tool/auth/blast-radius review.
- A concrete install decision.
- Required mitigations before trust expands.

## 4. Turn An OpenAPI Spec Into A Safer Tool Plan

```text
$openapi-to-mcp-skill Inspect ./openapi.json and design the smallest safe tool
surface. Separate read-only tools from write/destructive actions.
```

Useful helper:

```bash
python3 scripts/openapi_surface_audit.py ./openapi.json
```

Expected result:

- Operations grouped by workflow/tag.
- Read/write/destructive/admin/credential-sensitive classification.
- Confirmation gates for risky actions.
- A narrow MCP/tool-skill plan, not a blanket API wrapper.

## 5. Preserve Project Memory

```text
$agent-memory-ledger Create a durable project memory note for the architecture
decision we just made, including date, source files, decision, and follow-up.
```

Expected result:

- A short markdown memory entry.
- Source paths and decisions preserved.
- Future Codex sessions can start from the memory instead of rediscovering it.

## 6. Create A Local Repo Wiki

```text
$repo-to-wiki Build a concise markdown wiki for this repo. Cite source files,
keep pages short, and preserve open questions instead of inventing details.
```

Expected result:

- `wiki/sources.md`
- `wiki/overview.md`
- `wiki/architecture.md`
- optional focused concept pages only when useful

## 7. Audit A Skill Pack Before Sharing It

```text
$skill-quality-gate Audit this skill pack for trigger clarity, overlap,
unsafe instructions, missing references, and validation gaps.
```

Useful commands:

```bash
make ci
make validate
```

Expected result:

- Findings ordered by priority.
- Duplicate/overlap notes.
- Validation gaps.
- Concrete changes before publishing.

## 8. Create A Reusable Prompt Template

```text
$codex-prompt-template-builder Create a reusable Codex prompt template for a
plugin-orchestrated workbench. It should map app building, documents,
browser/computer control, admin connectors, media production, research,
safety gates, and validation into one copy/paste prompt.
```

Useful commands:

```bash
make templates
python3 scripts/prompt_template_catalog.py --table
```

Expected result:

- A reusable template in `prompt-templates/`.
- Clear placeholders instead of private account details.
- Skill/plugin routing lanes.
- Safety gates for untrusted tools, account actions, secrets, and production.
- Template catalog validation.

## 9. Run A Maintenance Pass

```text
$auto-skill-ops-supercharge-maintenance-pass Run a deterministic maintenance
pass and tell me whether installed skills, references, and scripts are in sync.
```

Useful command:

```bash
make validate
```

Expected result:

- Skill audit.
- Plugin discovery audit.
- Helper smoke tests.
- `quick_validate.py` results when available.
- Installed drift check after install sync.
