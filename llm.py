# llm.py
import os

PROVIDER = os.getenv("LLM_PROVIDER", "none").lower()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

TOPIC_WHY = {
    "ai": "Potential impact on model capabilities, costs, or safety.",
    "infra": "Could affect how teams deploy, scale, or cut latency/costs.",
    "security": "May affect risk posture or required patches.",
    "devtools": "Might speed up developer workflows or testing.",
    "data": "Implications for storage, retrieval, or analytics stacks.",
    "hardware": "Hardware shifts that ripple into performance and budgets.",
    "web": "Relevant to browser/platform features for product teams.",
}

def _first_good_paragraph(text: str | None) -> str:
    if not text:
        return ""
    for line in (p.strip() for p in text.split("\n")):
        if len(line) >= 40:
            return (line[:240].rstrip(".") + ".")
    return ""

def _rule_summary(title: str, text: str | None, topic: str | None) -> str:
    s1 = _first_good_paragraph(text) or (title.rstrip(".") + ".")
    why = TOPIC_WHY.get(topic or "", "Notable for product and engineering teams.")
    s2 = f"Why it matters: {why}"
    return f"{s1} {s2}"

def _openai_summary(title: str, text: str, topic: str | None) -> str:
    try:
        from openai import OpenAI
        client = OpenAI()  # reads OPENAI_API_KEY
        prompt = f"""
You are a staff analyst writing for product & engineering leaders.

Write 2–3 sentences:
1) What happened (product/research/policy), include one concrete detail from the excerpt.
2) Why it matters for builders (APIs, infra, ML, security, performance, cost/licensing).
Neutral, specific, no hype. No invented numbers.

Title: "{title}"
Topic: {topic or "general"}
Excerpt (may be partial/noisy):
\"\"\"{(text or '')[:6000]}\"\"\""""
        resp = client.chat.completions.create(
            model=OPENAI_MODEL, temperature=0.2, max_tokens=220,
            messages=[{"role":"user","content":prompt}]
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return _rule_summary(title, text, topic)

def _google_summary(title: str, text: str, topic: str | None) -> str:
    try:
        import google.generativeai as genai
        genai.configure()  # reads GOOGLE_API_KEY
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = f"""
You are a staff analyst. 2–3 sentences:
- First: what happened (one concrete detail).
- Second: why it matters for builders (infra/ML/security/costs/licensing).
Neutral, specific.

Title: "{title}"
Topic: {topic or "general"}
Excerpt:
\"\"\"{(text or '')[:6000]}\"\"\""""
        out = model.generate_content(prompt)
        return (out.text or "").strip()
    except Exception:
        return _rule_summary(title, text, topic)

def summarize(title: str, text: str | None, topic: str | None):
    """
    Returns (summary_text, source_tag)
    source_tag ∈ { 'article_llm_openai', 'article_llm_google', 'article_rule',
                   'comments_rule', 'title_only' }
    """
    if not text:
        return _rule_summary(title, text, topic), "title_only"

    if PROVIDER == "openai" and os.getenv("OPENAI_API_KEY"):
        return _openai_summary(title, text, topic), "article_llm_openai"
    if PROVIDER == "google" and os.getenv("GOOGLE_API_KEY"):
        return _google_summary(title, text, topic), "article_llm_google"
    return _rule_summary(title, text, topic), "article_rule"
