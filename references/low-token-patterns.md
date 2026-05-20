# Low-Token Patterns

Use these defaults whenever a task risks eating the context window.

## Context Budget

| Task type | Starting budget |
|---|---:|
| Small bug fix | 2-4 files, 3k-6k tokens |
| Feature in known area | 5-10 files, 8k-15k tokens |
| New repo orientation | README + manifests + tree + 3-5 entry files |
| Large refactor | architecture brief first, then file batches |
| Review | diff + tests + touched contracts, not whole repo |

## Retrieval Order

1. Read task, README, package manifests, and directory shape.
2. Search symbols with `rg` or a graph tool.
3. Read only exact files and line ranges needed.
4. Summarize facts into a compact task brief.
5. Work from the brief; refresh only when evidence goes stale.

## Stop Rules

- Stop reading when you can state the edit surface, invariants, and verification command.
- Stop adding context when new files repeat facts already captured in the brief.
- If a tool output is long, save the command and extract only the decision-relevant lines.
- For repeated project context, write it to a repo-local markdown file and reference it later.

## Output Shape

For low-token handoffs, use:

```md
# Task Brief

## Goal

## Relevant Files

## Current Behavior

## Required Change

## Constraints

## Verification

## Open Risks
```

## Anti-Patterns

- Reading full dependency directories.
- Re-reading the same files without a reason.
- Asking for a broad architecture explanation before defining the task.
- Letting a generated summary replace source evidence for risky edits.
- Installing an MCP server before inspecting its manifest, transport, permissions, and auth model.

