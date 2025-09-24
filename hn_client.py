import json
from urllib.request import urlopen
from urllib.error import URLError
import re
from html import unescape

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

def _clean_comment_text(html_text: str) -> str:
    """Clean HN comment HTML text"""
    if not html_text:
        return ""
    
    text = unescape(html_text)
    text = re.sub(r'<p>', '\n\n', text)
    text = re.sub(r'<br/?>', '\n', text)
    text = re.sub(r'</?[^>]+>', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()

def top_comments_text(story_id: int, k: int = 5) -> str:
    """Get text from top-level comments"""
    story = item(story_id)
    if not story or not story.get("kids"):
        return ""
    
    comment_texts = []
    for cid in story["kids"][:min(10, k * 2)]:
        comment = item(cid)
        if not comment or comment.get("deleted") or comment.get("dead"):
            continue
            
        raw_text = comment.get("text", "")
        if not raw_text:
            continue
            
        clean_text = _clean_comment_text(raw_text)
        if len(clean_text) >= 50:
            comment_texts.append(clean_text)
            
        if len(comment_texts) >= k:
            break
    
    return "\n\n---\n\n".join(comment_texts)[:4000]