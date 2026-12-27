#!/usr/bin/env python3
"""Print the media files the poster still needs: every file of an item whose last post
(main post or its Story) is less than a day ago or still to come. Same rule as publish.py --prune."""
import json, os, sys
from datetime import datetime, timedelta, timezone
now = datetime.now(timezone.utc)
keep = set()
for it in json.load(open(sys.argv[1], encoding="utf-8"))["items"]:
    last = datetime.fromisoformat(it["when"]) + timedelta(minutes=it.get("story_after_minutes") or 0)
    if now < last + timedelta(days=1): keep.update(it["files"] + ["tg/" + f for f in it["files"] if os.path.isfile("media/tg/" + f)])   # tg/ = lighter Telegram copies
print("\n".join(sorted(keep)))
