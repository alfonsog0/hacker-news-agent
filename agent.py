# # agent.py
# """
# Run: python agent.py
# Creates a Markdown digest with real article summaries (LLM if keys, else fallback).
# """
# import os, textwrap, datetime as dt
# from concurrent.futures import ThreadPoolExecutor, as_completed
# from dotenv import load_dotenv

# from hn_client import top_ids, hydrate, top_comments_text
# from filter import is_tech, tag_topics
# from rank import rank_score
# from fetch import fetch_article_text
# from llm import summarize

# load_dotenv()

# TOP_N = int(os.getenv("TOP_N", "12"))

# def _process_story(story):
#     # Determine topic (first tag if any)
#     tags = tag_topics(story["title"])
#     topic = tags[0] if tags else None

#     # Try to fetch article text; fallback to HN discussion text
#     text = fetch_article_text(story["url"])
#     src = "article"
#     if not text:
#         text = top_comments_text(story["id"], k=5)
#         src = "hn_discussion" if text else "title_only"

#     # Summarize
#     summary, tag = summarize(story["title"], text, topic)
#     return {
#         "story": story,
#         "tags": tags,
#         "topic": topic,
#         "summary": summary,
#         "summ_source": tag,
#         "content_source": src,
#     }

# def main():
#     today = dt.datetime.utcnow().strftime("%Y-%m-%d")
#     ids = top_ids(limit=200)
#     items = hydrate(ids, limit=150)

#     tech = [it for it in items if is_tech(it["title"])]
#     scored = sorted(tech, key=lambda it: rank_score(it["score"], it["comments"], it["time"]), reverse=True)
#     top = scored[:TOP_N]

#     results = []
#     with ThreadPoolExecutor(max_workers=8) as ex:
#         futures = {ex.submit(_process_story, it): it["id"] for it in top}
#         for fut in as_completed(futures):
#             results.append(fut.result())

#     # Build digest
#     lines = []
#     lines.append(f"# Hacker News Tech Digest — {today}\n")
#     lines.append(f"_Scanned {len(items)} stories • Found {len(tech)} tech-relevant • Summarized Top {TOP_N}_\n")

#     for i, r in enumerate(results, 1):
#         it = r["story"]
#         badge = ", ".join(r["tags"]) or "general"
#         lines.append(f"### {i}. {it['title']}")
#         lines.append(f"*Score:* {it['score']}  •  *Comments:* {it['comments']}  •  *Tags:* `{badge}`")
#         src_label = {
#             "article_llm_openai": "Summarized from article (LLM/OpenAI)",
#             "article_llm_google": "Summarized from article (LLM/Google)",
#             "article_rule": "Summarized from article (rule-based)",
#             "comments_rule": "Summarized from HN discussion",
#             "title_only": "Summary from title only",
#         }.get(r["summ_source"], r["summ_source"])
#         lines.append(f"*Source:* {src_label}")
#         lines.append(textwrap.fill(r["summary"], width=100))
#         lines.append("")

#     os.makedirs("sample_output", exist_ok=True)
#     out_path = f"sample_output/digest_{today}.md"
#     with open(out_path, "w", encoding="utf-8") as f:
#         f.write("\n".join(lines))
#     print(f"✅ Digest written to {out_path}")

# if __name__ == "__main__":
#     main()


# agent.py (IMPROVED VERSION)
"""
Run: python agent.py
Creates a Markdown digest with real article summaries AND sends via email
"""
import os, textwrap, datetime as dt
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

from hn_client import top_ids, hydrate, top_comments_text
from filter import is_tech, tag_topics
from rank import rank_score
from fetch import fetch_article_text
from llm import summarize
from email_sender import send_digest  # NEW IMPORT

load_dotenv()

TOP_N = int(os.getenv("TOP_N", "12"))
SEND_EMAIL = os.getenv("SEND_EMAIL", "false").lower() == "true"

def _process_story(story):
    # Determine topic (first tag if any)
    tags = tag_topics(story["title"])
    topic = tags[0] if tags else None

    # Try to fetch article text; fallback to HN discussion text
    text = fetch_article_text(story["url"])
    src = "article"
    if not text:
        text = top_comments_text(story["id"], k=5)
        src = "hn_discussion" if text else "title_only"

    # Summarize
    summary, tag = summarize(story["title"], text, topic)
    return {
        "story": story,
        "tags": tags,
        "topic": topic,
        "summary": summary,
        "summ_source": tag,
        "content_source": src,
    }

def main():
    today = dt.datetime.utcnow().strftime("%Y-%m-%d")
    ids = top_ids(limit=200)
    items = hydrate(ids, limit=150)

    tech = [it for it in items if is_tech(it["title"])]
    scored = sorted(tech, key=lambda it: rank_score(it["score"], it["comments"], it["time"]), reverse=True)
    top = scored[:TOP_N]

    results = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = {ex.submit(_process_story, it): it["id"] for it in top}
        for fut in as_completed(futures):
            results.append(fut.result())

    # Build digest
    lines = []
    lines.append(f"# Hacker News Tech Digest — {today}\n")
    lines.append(f"_Scanned {len(items)} stories • Found {len(tech)} tech-relevant • Summarized Top {TOP_N}_\n")

    for i, r in enumerate(results, 1):
        it = r["story"]
        badge = ", ".join(r["tags"]) or "general"
        lines.append(f"### {i}. [{it['title']}]({it['url']})")
        lines.append(f"*Score:* {it['score']}  •  *Comments:* {it['comments']}  •  *Tags:* `{badge}`")
        src_label = {
            "article_llm_openai": "Summarized from article (LLM/OpenAI)",
            "article_llm_google": "Summarized from article (LLM/Google)",
            "article_rule": "Summarized from article (rule-based)",
            "comments_rule": "Summarized from HN discussion",
            "title_only": "Summary from title only",
        }.get(r["summ_source"], r["summ_source"])
        lines.append(f"*Source:* {src_label}")
        lines.append(textwrap.fill(r["summary"], width=100))
        lines.append("")

    os.makedirs("sample_output", exist_ok=True)
    out_path = f"sample_output/digest_{today}.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"✅ Digest written to {out_path}")

    # NEW: Send email if configured
    if SEND_EMAIL:
        email_success = send_digest(out_path, f"🚀 HN Tech Digest — {today}")
        if email_success:
            print("✅ Email sent successfully")
        else:
            print("⚠️  Email sending failed")
    else:
        print("ℹ️  Email disabled. Set SEND_EMAIL=true to enable.")

if __name__ == "__main__":
    main()
    