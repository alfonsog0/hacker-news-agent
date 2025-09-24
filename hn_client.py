# hn_client.py
import json
from urllib.request import urlopen
from urllib.error import URLError

BASE = "https://hacker-news.firebaseio.com/v0"

def _get(path: str):
    with urlopen(f"{BASE}/{path}") as r:
        return json.load(r)

def top_ids(limit=200):
    try:
        ids = _get("topstories.json")
        return ids[:limit]
    except URLError:
        return []

def item(item_id: int):
    try:
        return _get(f"item/{item_id}.json")
    except URLError:
        return None

def hydrate(ids, limit=150):
    out = []
    for _id in ids[:limit]:
        it = item(_id)
        if not it or it.get("type") != "story" or not it.get("title"):
            continue
        out.append({
            "id": it["id"],
            "title": it["title"],
            "url": it.get("url", f"https://news.ycombinator.com/item?id={it['id']}"),
            "score": it.get("score", 0),
            "comments": it.get("descendants", 0),
            "time": it.get("time", 0),
            "by": it.get("by", ""),
            "kids": it.get("kids", []),
            "text": it.get("text", ""),
        })
    return out

def top_comments_text(story_id: int, k: int = 5) -> str:
    """Concatenate up to k top-level comments' text (simple order)."""
    it = item(story_id)
    if not it or not it.get("kids"):
        return ""
    parts = []
    to_try = it["kids"][: max(3, k * 2)]
    for cid in to_try:
        c = item(cid)
        if not c or c.get("deleted") or c.get("dead"):
            continue
        t = c.get("text", "")
        if t:
            parts.append(t)
        if len(parts) >= k:
            break
    return "\n\n".join(parts)
