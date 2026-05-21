#!/usr/bin/env bash
set -euo pipefail

plugin_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
home_dir="${HOME:-}"
if [ -z "${CODEX_SKILLS_DIR:-}" ] && [ -z "$home_dir" ]; then
  echo "Set HOME or CODEX_SKILLS_DIR before installing skills." >&2
  exit 2
fi
dest_base="${CODEX_SKILLS_DIR:-$home_dir/.codex/skills}"

mkdir -p "$dest_base"

rewrite_paths_expr='s#../../references/#references/#g; s#plugins/codex-supercharge/scripts/#scripts/#g; s#plugins/codex-supercharge/references/#references/#g'

for src in "$plugin_dir"/skills/*; do
  [ -d "$src" ] || continue
  name="$(basename "$src")"
  if [ ! -f "$src/SKILL.md" ]; then
    echo "Skill directory missing SKILL.md: $src" >&2
    exit 1
  fi
  dest="$dest_base/$name"

  mkdir -p "$dest"
  cp -R "$src/." "$dest/"
  mkdir -p "$dest/references" "$dest/scripts"
  cp -R "$plugin_dir/references/." "$dest/references/"
  cp -R "$plugin_dir/scripts/." "$dest/scripts/"
  chmod +x "$dest"/scripts/*.sh 2>/dev/null || true

  if [ -f "$dest/SKILL.md" ]; then
    perl -0pi -e "$rewrite_paths_expr" "$dest/SKILL.md"
  fi
  find "$dest/references" -type f -name '*.md' -exec perl -0pi -e "$rewrite_paths_expr" {} +
done

echo "Installed $(find "$plugin_dir/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ') skills to $dest_base"
