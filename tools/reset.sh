#!/usr/bin/env bash
# Weekly: keep only the media the schedule still needs and start the history again,
# so this repo never grows past about one week of loads.
set -euo pipefail
curl -fsS https://raw.githubusercontent.com/MaeenRecitations/maeen-publisher/main/schedule.json -o /tmp/schedule.json
python3 tools/keep.py /tmp/schedule.json > /tmp/keep.txt
[ -s /tmp/keep.txt ] || { echo "empty keep list: not resetting"; exit 1; }
gone=0
while IFS= read -r -d '' f; do
  rel=${f#media/}
  case "$rel" in test/*) continue ;; esac
  grep -qxF "$rel" /tmp/keep.txt || { rm -f "$f"; gone=$((gone+1)); }
done < <(find media -type f -print0)
missing=$(while read -r k; do [ -f "media/$k" ] || echo "$k"; done < /tmp/keep.txt | wc -l)
echo "removed $gone files; $missing needed files not here yet (sync adds them)"
date -u +%F > .last-reset
git checkout -q --orphan fresh
git add -A
git commit -qm "weekly reset: media still needed on $(date -u +%F)"
git push -q -f origin fresh:main
git branch -M fresh main
