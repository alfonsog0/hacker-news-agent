#!/usr/bin/env python3
"""
Minimal automated agent: pulls Hacker News top stories, filters tech topics,
ranks, writes a short 'why it matters' digest in Markdown.
Run: python hn_agent_min.py
"""

import os, time, math, json, textwrap, datetime as dt
from urllib.request import urlopen
from urllib.error import URLError

TECH_KEYWORDS = {
    "ai": ["ai", "gpt", "llm", "openai", "anthropic", "llama", "rag", "agent"],
    "infra": ["aws", "gcp", "azure", "kubernetes", "docker", "serverless", "latency"],
    "security": ["cve", "rce", "xss", "security", "breach", "privacy", "encryption"],
    "devtools": ["compiler", "sdk", "api", "framework", "typescript", "python", "rust", "go"],
    "data": ["postgres", "database", "vector", "faiss", "weaviate", "qdrant", "spark"],
    "hardware": ["nvidia", "gpu", "chip", "arm", "riscv"],
}

def hn_json(path):
    with urlopen(f"https://hacker-news.firebaseio.com/v0/{path}") as r:
        return json.load(r)

def fetch_items(ids, limit=150):
    out = []
    for _id in ids[:limit]:
        try:
            item = hn_json(f"item/{_id}.json")
            if item and item.get("type") == "story" and item.get("title"):
                out.append({
                    "id": item["id"],
                    "title": item["title"],
                    "url": item.get("url", f"https://news.ycombinator.com/item?id={item['id']}"),
                    "score": item.get("score", 0),
                    "comments": item.get("descendants", 0),
                    "time": item.get("time", 0),
                    "by": item.get("by", ""),
                })
        except URLError:
            continue
    return out

def tag_topics(title: str):
    t = title.lower()
    tags = []
    for tag, kws in TECH_KEYWORDS.items():
        if any(k in t for k in kws):
            tags.append(tag)
    return tags

def is_tech(title: str):
    return len(tag_topics(title)) > 0

def rank_score(score, comments, unix_time):
    hours = max(0.0, (time.time() - unix_time) / 3600.0)
    fresh = max(0.0, 1 - hours / 24.0)  # favor last 24h
    sig = lambda x, k: 1 / (1 + math.exp(-x / k))
    return 0.5 * sig(score, 50) + 0.3 * sig(comments, 50) + 0.2 * fresh

def summarize(item):
    tags = ", ".join(tag_topics(item["title"])) or "general"
    why = {
        "ai": "Potential impact on model capabilities, costs, or safety.",
        "infra": "Could change how teams deploy, scale, or cut latency/costs.",
        "security": "May affect risk posture or required patches.",
        "devtools": "Might speed up developer workflows or testing.",
        "data": "Implications for storage, retrieval, or analytics stacks.",
        "hardware": "Hardware shifts ripple into performance and budgets.",
    }
    key = tag_topics(item["title"])[:1]
    implication = why.get(key[0], "Notable for product and engineering teams.")
    return (
        f"{item['title']} — Score {item['score']}, {item['comments']} comments. "
        f"Tags: {tags}. Why it matters: {implication}"
    )

def main():
    today = dt.datetime.utcnow().strftime("%Y-%m-%d")
    try:
        top_ids = hn_json("topstories.json")
    except URLError as e:
        raise SystemExit(f"Could not reach HN API: {e}")

    items = fetch_items(top_ids, limit=150)
    tech = [it for it in items if is_tech(it["title"])]
    scored = sorted(tech, key=lambda it: rank_score(it["score"], it["comments"], it["time"]), reverse=True)
    top = scored[:10]

    os.makedirs("sample_output", exist_ok=True)
    out_path = f"sample_output/digest_{today}.md"

    lines = []
    lines.append(f"# Hacker News Tech Digest — {today}\n")
    lines.append(f"_Scanned {len(items)} stories • Found {len(tech)} tech-relevant • Showing Top 10_\n")
    for i, it in enumerate(top, 1):
        tags = ", ".join(tag_topics(it["title"])) or "general"
        lines.append(f"### {i}. [{it['title']}]({it['url']})")
        lines.append(f"*Score:* {it['score']}  •  *Comments:* {it['comments']}  •  *Tags:* `{tags}`")
        lines.append(textwrap.fill(summarize(it), width=100))
        lines.append("")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ Digest written to {out_path}")

if __name__ == "__main__":
    main()
