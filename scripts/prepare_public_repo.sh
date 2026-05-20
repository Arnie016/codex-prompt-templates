#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Prepare a clean public copy of Codex Agent Skills.

Usage:
  scripts/prepare_public_repo.sh <destination>

The destination must not already exist. The copy excludes local caches, source
clones, private memory, generated logs, virtualenvs, and other files that should
not be uploaded to GitHub.
EOF
}

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
  usage
  exit 0
fi

dest="${1:-}"
if [ -z "$dest" ]; then
  usage >&2
  exit 2
fi

plugin_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest_abs="$(python3 - "$dest" <<'PY'
import sys
from pathlib import Path
print(Path(sys.argv[1]).expanduser().resolve())
PY
)"

if [ -e "$dest_abs" ]; then
  echo "Destination already exists: $dest_abs" >&2
  exit 2
fi

mkdir -p "$dest_abs"

if command -v rsync >/dev/null 2>&1; then
  rsync -a "$plugin_dir/" "$dest_abs/" \
    --exclude '.git/' \
    --exclude '.DS_Store' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '*.pyo' \
    --exclude '.agent-runs/' \
    --exclude '.memsearch/' \
    --exclude 'automations/' \
    --exclude 'sources/' \
    --exclude 'vendor/' \
    --exclude 'tmp/' \
    --exclude 'dist/' \
    --exclude 'build/' \
    --exclude '*.log' \
    --exclude '.env' \
    --exclude '.env.*' \
    --exclude '*.pem' \
    --exclude '*.key' \
    --exclude '*.p12' \
    --exclude '*.pfx'
else
  (cd "$plugin_dir" && tar \
    --exclude='.git' \
    --exclude='.DS_Store' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='*.pyo' \
    --exclude='.agent-runs' \
    --exclude='.memsearch' \
    --exclude='automations' \
    --exclude='sources' \
    --exclude='vendor' \
    --exclude='tmp' \
    --exclude='dist' \
    --exclude='build' \
    --exclude='*.log' \
    --exclude='.env' \
    --exclude='.env.*' \
    --exclude='*.pem' \
    --exclude='*.key' \
    --exclude='*.p12' \
    --exclude='*.pfx' \
    -cf - .) | (cd "$dest_abs" && tar -xf -)
fi

echo "Prepared public repo copy: $dest_abs"
echo "Next:"
echo "  cd \"$dest_abs\""
echo "  git init"
echo "  make ci"
echo "  git add ."
echo "  git commit -m 'Initial Codex Agent Skills release'"
