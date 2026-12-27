#!/usr/bin/env bash
# Copy new or changed media the schedule still needs from maeen-publisher into media/ (never deletes).
# Bridge while load scripts still write to maeen-publisher; reset.sh does the clean-up.
set -euo pipefail
head=$(git ls-remote https://github.com/MaeenRecitations/maeen-publisher refs/heads/main | cut -f1)
[ "$head" = "$(cat .last-sync 2>/dev/null || true)" ] && exit 0
rm -rf /tmp/pub
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/MaeenRecitations/maeen-publisher /tmp/pub
git -C /tmp/pub sparse-checkout set media
python3 tools/keep.py /tmp/pub/schedule.json > /tmp/keep.txt
mkdir -p media
# only files the schedule still needs (old posted files are left out; the weekly reset removes them here)
(cd /tmp/pub/media && while read -r f; do [ -f "$f" ] && printf '%s\n' "$f"; done < /tmp/keep.txt) > /tmp/have.txt
rsync -a --checksum --files-from=/tmp/have.txt /tmp/pub/media/ media/
[ -d /tmp/pub/media/test ] && rsync -a --checksum /tmp/pub/media/test/ media/test/
echo "$head" > .last-sync
git add -A media .last-sync
git diff --cached --quiet && exit 0
git commit -qm "sync media from maeen-publisher ${head:0:7}"
git push -q origin HEAD:main
