#!/usr/bin/env bash
set -euo pipefail

project_root="${1:-}"
if [ -z "$project_root" ]; then
  project_root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
fi

case "$project_root" in
  /*) ;;
  *) project_root="$(cd "$project_root" && pwd)" ;;
esac

base="$(basename "$project_root" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/_/g; s/^_//; s/_$//' | cut -c1-40)"
if [ -z "$base" ]; then
  base="project"
fi

if command -v sha256sum >/dev/null 2>&1; then
  hash="$(printf '%s' "$project_root" | sha256sum | awk '{print substr($1, 1, 8)}')"
elif command -v shasum >/dev/null 2>&1; then
  hash="$(printf '%s' "$project_root" | shasum -a 256 | awk '{print substr($1, 1, 8)}')"
else
  hash="$(python3 -c 'import hashlib, sys; print(hashlib.sha256(sys.argv[1].encode()).hexdigest()[:8])' "$project_root")"
fi

printf 'ms_%s_%s\n' "$base" "$hash"
