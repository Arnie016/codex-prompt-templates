#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Sync Codex Agent Skills into an existing public git worktree.

Usage:
  scripts/sync_public_repo.sh [--apply] [--allow-dirty] <destination>

Default mode is a dry run. Use --apply to copy files. The sync preserves the
destination .git directory, excludes private/local artifacts, prunes generated
cache files, and deletes stale tracked payload files only during --apply so the
destination mirrors this pack.

The destination must already exist and must be a git worktree unless
--allow-dirty is used with a deliberate non-clean target.
EOF
}

mode="dry-run"
allow_dirty="0"
dest=""

while [ "${1:-}" != "" ]; do
  case "$1" in
    --apply)
      mode="apply"
      shift
      ;;
    --dry-run)
      mode="dry-run"
      shift
      ;;
    --allow-dirty)
      allow_dirty="1"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "Unknown arg: $1" >&2
      usage >&2
      exit 2
      ;;
    *)
      if [ -n "$dest" ]; then
        echo "Only one destination may be provided." >&2
        usage >&2
        exit 2
      fi
      dest="$1"
      shift
      ;;
  esac
done

if [ -z "$dest" ]; then
  usage >&2
  exit 2
fi

if ! command -v rsync >/dev/null 2>&1; then
  echo "sync_public_repo.sh requires rsync." >&2
  exit 2
fi

plugin_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest_abs="$(python3 - "$dest" <<'PY'
import sys
from pathlib import Path
print(Path(sys.argv[1]).expanduser().resolve())
PY
)"

if [ ! -d "$dest_abs" ]; then
  echo "Destination must already exist: $dest_abs" >&2
  exit 2
fi

if [ "$dest_abs" = "$plugin_dir" ]; then
  echo "Destination cannot be the plugin source directory." >&2
  exit 2
fi

if [ ! -d "$dest_abs/.git" ]; then
  echo "Destination must be an existing git worktree with a .git directory: $dest_abs" >&2
  exit 2
fi

if [ "$mode" = "apply" ] && [ "$allow_dirty" != "1" ]; then
  dirty="$(git -C "$dest_abs" status --short)"
  if [ -n "$dirty" ]; then
    echo "Destination has uncommitted changes. Commit, clean, or rerun with --allow-dirty." >&2
    printf '%s\n' "$dirty" >&2
    exit 1
  fi
fi

rsync_args=(
  -a
  --itemize-changes
  --delete
  --exclude '.git/'
  --exclude '.DS_Store'
  --exclude '__pycache__/'
  --exclude '*.pyc'
  --exclude '*.pyo'
  --exclude '.agent-runs/'
  --exclude '.memsearch/'
  --exclude 'automations/'
  --exclude 'sources/'
  --exclude 'vendor/'
  --exclude 'tmp/'
  --exclude 'dist/'
  --exclude 'build/'
  --exclude '*.log'
  --exclude '.env'
  --exclude '.env.*'
  --exclude '*.pem'
  --exclude '*.key'
  --exclude '*.p12'
  --exclude '*.pfx'
)

if [ "$mode" = "dry-run" ]; then
  rsync_args+=(--dry-run)
  echo "Dry run: $plugin_dir -> $dest_abs"
else
  echo "Applying sync: $plugin_dir -> $dest_abs"
fi

rsync "${rsync_args[@]}" "$plugin_dir/" "$dest_abs/"

if [ "$mode" = "apply" ]; then
  find "$dest_abs" -path "$dest_abs/.git" -prune -o -name '.DS_Store' -type f -delete
  find "$dest_abs" -path "$dest_abs/.git" -prune -o -name '__pycache__' -type d -prune -exec rm -rf {} +
  find "$dest_abs" -path "$dest_abs/.git" -prune -o \( -name '*.pyc' -o -name '*.pyo' \) -type f -delete
fi
