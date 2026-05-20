#!/usr/bin/env bash
set -euo pipefail

root="${1:-.}"
cd "$root"

echo "# Repo Snapshot"
echo
echo "Path: $(pwd)"
echo

echo "## Git"
git rev-parse --is-inside-work-tree >/dev/null 2>&1 && {
  echo "Branch: $(git branch --show-current 2>/dev/null || true)"
  echo "Head: $(git rev-parse --short HEAD 2>/dev/null || true)"
  echo
} || true

echo "## Manifests"
find . -maxdepth 3 \( -name package.json -o -name pyproject.toml -o -name Cargo.toml -o -name go.mod -o -name requirements.txt -o -name pnpm-lock.yaml -o -name package-lock.json -o -name uv.lock \) -print | sort
echo

echo "## Top-Level Tree"
find . -maxdepth 2 -type d -not -path '*/.git*' -not -path '*/node_modules*' -not -path '*/.venv*' -print | sort | head -120
echo

echo "## File Count"
if command -v rg >/dev/null 2>&1; then
  rg --files | wc -l | tr -d ' '
else
  find . -type f -not -path '*/.git/*' | wc -l | tr -d ' '
fi
echo

echo "## Candidate Entry Files"
if command -v rg >/dev/null 2>&1; then
  rg --files | rg '(^|/)(main|index|app|server|cli|routes|api|worker|agent)\.(ts|tsx|js|jsx|py|go|rs)$' | head -80 || true
else
  find . -type f \( -name main.py -o -name index.ts -o -name app.ts -o -name server.ts -o -name cli.py \) | head -80 || true
fi
