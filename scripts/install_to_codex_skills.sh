#!/usr/bin/env bash
set -euo pipefail

plugin_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
home_dir="${HOME:-}"
if [ -z "${CODEX_SKILLS_DIR:-}" ] && [ -z "$home_dir" ]; then
  echo "Set HOME or CODEX_SKILLS_DIR before installing skills." >&2
  exit 2
fi
dest_base="${CODEX_SKILLS_DIR:-$home_dir/.codex/skills}"

if ! command -v rsync >/dev/null 2>&1; then
  echo "install_to_codex_skills.sh requires rsync." >&2
  exit 2
fi

mkdir -p "$dest_base"

rewrite_paths_expr='s#../../references/#references/#g; s#plugins/codex-supercharge/scripts/#scripts/#g; s#plugins/codex-supercharge/references/#references/#g'

rsync_excludes=(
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

sync_tree() {
  local src="$1"
  local dest="$2"
  mkdir -p "$dest"
  rsync -a --delete "${rsync_excludes[@]}" "$src/." "$dest/"
}

prune_generated_artifacts() {
  local root="$1"
  find "$root" -name '.DS_Store' -type f -delete
  find "$root" -name '__pycache__' -type d -prune -exec rm -rf {} +
  find "$root" \( -name '*.pyc' -o -name '*.pyo' \) -type f -delete
}

for src in "$plugin_dir"/skills/*; do
  [ -d "$src" ] || continue
  name="$(basename "$src")"
  if [ ! -f "$src/SKILL.md" ]; then
    echo "Skill directory missing SKILL.md: $src" >&2
    exit 1
  fi
  dest="$dest_base/$name"

  sync_tree "$src" "$dest"
  sync_tree "$plugin_dir/references" "$dest/references"
  sync_tree "$plugin_dir/scripts" "$dest/scripts"
  chmod +x "$dest"/scripts/*.sh 2>/dev/null || true

  if [ -f "$dest/SKILL.md" ]; then
    perl -0pi -e "$rewrite_paths_expr" "$dest/SKILL.md"
  fi
  find "$dest/references" -type f -name '*.md' -exec perl -0pi -e "$rewrite_paths_expr" {} +
  prune_generated_artifacts "$dest"
done

echo "Installed $(find "$plugin_dir/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ') skills to $dest_base"
