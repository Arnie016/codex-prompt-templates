# memsearch + Codex: semantic memory workflow (notes)

This page captures the *pattern* (and local source pointers) for using the
`memsearch` CLI as a semantic index over markdown memory files, with a
progressive-disclosure recall loop.

Local source clone (read-only reference): `sources/memsearch/`.

## What memsearch is (pattern)

- Source-of-truth memory files are plain markdown under:
  - `.memsearch/memory/YYYY-MM-DD.md` (per project)
- A Milvus (or Milvus Lite) index is a derived cache that can be rebuilt from
  the markdown at any time.
- Recall uses three layers:
  1. **L1 Search**: `memsearch search ... --json-output`
  2. **L2 Expand**: `memsearch expand <chunk_hash> ...` (or direct file read)
  3. **L3 Transcript** (optional): drill into the original transcript if an
     anchor indicates where it lives.

See: `sources/memsearch/plugins/codex/README.md` and
`sources/memsearch/plugins/codex/skills/memory-recall/SKILL.md`.

## Safety / trust notes

- License: MIT (`sources/memsearch/LICENSE`).
- Treat installers as untrusted until reviewed. The upstream Codex plugin
  installer contains a `curl | sh` path to install `uv` if `memsearch` is not
  present: `sources/memsearch/plugins/codex/scripts/install.sh`.
- Prefer a manual install where *you* install Python tooling through your normal
  trusted method, then run `memsearch` directly.

## Minimal manual workflow (no hooks)

This is the safest path when you only want semantic recall on demand.

1. Ensure `.memsearch/memory/` exists (or use `.codex-memory/` + `rg` instead).
2. Derive a stable per-project collection name:

```bash
PROJECT_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
COLLECTION="$(plugins/codex-supercharge/scripts/derive_memsearch_collection.sh "$PROJECT_ROOT")"
echo "$COLLECTION"
```

The helper normalizes the project basename and appends an 8-character hash of
the absolute project path, so separate checkouts with the same basename do not
share a vector collection by accident.

3. Index (first time, or after big edits):

```bash
memsearch index "$PROJECT_ROOT/.memsearch/memory" --collection "$COLLECTION"
```

4. Recall:

```bash
memsearch search "why did we choose X?" --top-k 5 --json-output --collection "$COLLECTION"
memsearch expand <chunk_hash> --collection "$COLLECTION"
```

If `expand` fails, read the `source` file path from the JSON search result and
use a line-range read:

```bash
sed -n '<start_line>,<end_line>p' "<source>"
```

## When to prefer hooks

Hooks are useful if you want automatic end-of-turn capture + indexing, but they
require shell execution and (often) network access on first run (local ONNX
model download). If you do this, keep a tight safety posture and understand the
blast radius of `~/.codex/hooks.json`.
