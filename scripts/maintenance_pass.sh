#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Codex Supercharge maintenance pass

Usage:
  maintenance_pass.sh [--skills-dir <dir>] [--install]

Runs:
  - scripts/skill_audit.sh on the skills directory
  - scripts/plugin_discovery_audit.py on plugin routing/index/defaultPrompt
  - scripts/validate_helpers.sh for script syntax and smoke checks
  - quick_validate.py on each skill folder
  - (optional) scripts/install_to_codex_skills.sh to sync installed copies
  - (optional) scripts/installed_drift.py after install to verify copied payloads

Environment:
  CODEX_SKILLS_DIR   Destination dir for --install (default: $HOME/.codex/skills)
  QUICK_VALIDATE_PY  Path to quick_validate.py (default: $HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py)
EOF
}

plugin_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
skills_dir="$plugin_dir/skills"
do_install="0"

while [ "${1:-}" != "" ]; do
  case "$1" in
    --skills-dir)
      skills_dir="${2:-}"
      shift 2
      ;;
    --install)
      do_install="1"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown arg: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ ! -d "$skills_dir" ]; then
  echo "Skills dir not found: $skills_dir" >&2
  exit 2
fi

home_dir="${HOME:-}"
if [ -z "${QUICK_VALIDATE_PY:-}" ] && [ -z "$home_dir" ]; then
  echo "Set HOME or QUICK_VALIDATE_PY before running quick validation." >&2
  exit 2
fi
quick_validate_py="${QUICK_VALIDATE_PY:-$home_dir/.codex/skills/.system/skill-creator/scripts/quick_validate.py}"
if [ ! -f "$quick_validate_py" ]; then
  echo "quick_validate.py not found at: $quick_validate_py" >&2
  echo "Set QUICK_VALIDATE_PY or install the system skill-creator." >&2
  exit 2
fi

echo "== Skill audit =="
"$plugin_dir/scripts/skill_audit.sh" "$skills_dir"

echo "== Plugin discovery audit =="
python3 "$plugin_dir/scripts/plugin_discovery_audit.py" --plugin-root "$plugin_dir"

echo "== Helper validation =="
"$plugin_dir/scripts/validate_helpers.sh"

echo "== quick_validate.py =="
failures="0"
for dir in "$skills_dir"/*; do
  [ -d "$dir" ] || continue
  [ -f "$dir/SKILL.md" ] || continue
  name="$(basename "$dir")"
  echo "-- $name"
  if ! python3 "$quick_validate_py" "$dir"; then
    failures="$((failures + 1))"
  fi
done

if [ "$failures" -ne 0 ]; then
  echo "Validation failures: $failures" >&2
  exit 1
fi

if [ "$do_install" = "1" ]; then
  echo "== install_to_codex_skills.sh =="
  "$plugin_dir/scripts/install_to_codex_skills.sh"

  echo "== installed_drift.py =="
  python3 "$plugin_dir/scripts/installed_drift.py"
fi

echo "OK"
