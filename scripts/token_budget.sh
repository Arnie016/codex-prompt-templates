#!/usr/bin/env bash
set -euo pipefail

root="${1:-.}"
cd "$root"

echo "# Approx Token Budget"
echo
echo "Approximation: tokens = bytes / 4. Use for triage only."
echo
printf "%12s  %12s  %s\n" "bytes" "tokens" "file"

if command -v rg >/dev/null 2>&1; then
  files=$(rg --files)
else
  files=$(find . -type f -not -path '*/.git/*')
fi

printf "%s\n" "$files" |
  while IFS= read -r file; do
    [ -f "$file" ] || continue
    bytes=$(wc -c < "$file" | tr -d ' ')
    tokens=$(( (bytes + 3) / 4 ))
    printf "%12d  %12d  %s\n" "$bytes" "$tokens" "$file"
  done |
  sort -nr |
  head -80

