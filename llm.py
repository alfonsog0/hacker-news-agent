# llm.py - IMPROVED VERSION
import os
import logging
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "none").lower()
#PROVIDER = "google" #force google
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

TOPIC_WHY = {
    "ai": "Potential impact on model capabilities, costs, or safety concerns.",
    "infra": "Could affect how teams deploy, scale, or cut latency/costs.",
    "security": "May affect risk posture or required patches and compliance.",
    "devtools": "Might speed up developer workflows, testing, or build processes.",
    "data": "Implications for storage, retrieval, analytics stacks, or data privacy.",
    "hardware": "Hardware shifts that ripple into performance and budgets.",
    "web": "Relevant to browser/platform features and web development.",
}

def _first_good_paragraph(text: str | None) -> str:
    """Extract first meaningful paragraph from text"""
    if not text:
        return ""
    
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    for para in paragraphs:
        # Skip short lines, headers, navigation text
        if (len(para) >= 50 and 
            not para.isupper() and 
            not para.startswith("By ") and
            not any(skip in para.lower() for skip in ["cookie", "subscribe", "share", "follow us"])):
            return para[:300].rstrip(".") + "."
    
    # Fallback to first substantial paragraph
    for para in paragraphs:
        if len(para) >= 30:
            return para[:200].rstrip(".") + "."
    
    return ""

def _rule_summary(title: str, text: str | None, topic: str | None) -> str:
    """Improved rule-based summary"""
    # Get first good content
    content = _first_good_paragraph(text)
    
    if not content or len(content) < 30:
        # Create a better title-based summary
        if topic:
            content = f"Discussion about {title.rstrip('.')} focuses on {topic} implications for development teams."
        else:
            content = f"New development: {title.rstrip('.')} generating significant discussion in the tech community."
    
    # Get topic-specific insight  
    why = TOPIC_WHY.get(topic or "", "Notable development for product and engineering teams.")
    
    # Clean up the summary
    if len(content) > 180:
        content = content[:180].rstrip() + "..."
    
    return f"{content} Why it matters: {why}"

def _openai_summary(title: str, text: str, topic: str | None) -> str:
    """Improved OpenAI summarization with better prompt"""
    try:
        from openai import OpenAI
        client = OpenAI()  # reads OPENAI_API_KEY
        
        # Better prompt engineering
        system_prompt = """You are a senior tech analyst writing for product and engineering leaders. 
Your summaries help busy technical leaders understand what matters.

Write exactly 2-3 sentences:
1. WHAT: What happened or was announced (include one concrete detail)
2. WHY: Why this matters for engineering teams (APIs, performance, costs, security, tooling)

Be specific and actionable. No hype or marketing language."""

        user_prompt = f"""Title: "{title}"
Topic: {topic or "general tech"}
Content excerpt:
{(text or '')[:4000]}

Write a 2-3 sentence summary following the format above."""

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            temperature=0.1,  # Lower for more consistent output
            max_tokens=150,   # Shorter for concise summaries
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        
        summary = response.choices[0].message.content.strip()
        logger.debug(f"OpenAI summary generated: {len(summary)} chars")
        return summary
        
    except Exception as e:
        logger.warning(f"OpenAI summarization failed: {e}")
        return _rule_summary(title, text, topic)

def _google_summary(title: str, text: str, topic: str | None) -> str:
    """Improved Google AI summarization"""
    try:
        import google.generativeai as genai
        genai.configure()  # reads GOOGLE_API_KEY
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = f"""You are a senior tech analyst. Write a concise 2-3 sentence summary for engineering leaders.

Format:
- First sentence: What happened (include one specific detail from the content)
- Second sentence: Why this matters for product/engineering teams (performance, costs, security, APIs, tooling)

Be specific and actionable, not hype.

Title: "{title}"
Topic: {topic or "technology"}
Content:
{(text or '')[:4000]}

Summary:"""

        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.2,
                "max_output_tokens": 200,
            }
        )
        
        summary = (response.text or "").strip()
        if summary and len(summary) > 20:
            logger.debug(f"Google AI summary generated: {len(summary)} chars")
            return summary
        else:
            logger.warning("Google AI returned empty/short summary")
            return _rule_summary(title, text, topic)
            
    except Exception as e:
        logger.warning(f"Google AI summarization failed: {e}")
        return _rule_summary(title, text, topic)

def summarize(title: str, text: str | None, topic: str | None):
    """
    Generate summary with improved fallback chain
    Returns (summary_text, source_tag)
    """
    
    # Log what we're working with
    text_len = len(text) if text else 0
    logger.debug(f"Summarizing '{title[:50]}...' with {text_len} chars of content")
    
    # If no content, use title-only
    if not text or len(text.strip()) < 50:
        return _rule_summary(title, text, topic), "title_only"
    
    # Try LLM providers
    if PROVIDER == "openai" and os.getenv("OPENAI_API_KEY"):
        summary = _openai_summary(title, text, topic)
        return summary, "article_llm_openai"
    
    elif PROVIDER == "google" and os.getenv("GOOGLE_API_KEY"):
        summary = _google_summary(title, text, topic)
        return summary, "article_llm_google"
    
    text_len = len(text) if text else 0
    print(f"DEBUG: Summarizing '{title[:30]}...' with {text_len} chars, provider={PROVIDER}")
    
    # Fallback to improved rule-based
    return _rule_summary(title, text, topic), "article_rule"

def test_summarization():
    """Test function"""
    test_title = "New Framework Laptop with Better Performance"
    test_text = """Framework has announced a new laptop model featuring improved performance and modularity. 
    The laptop includes upgraded processors and better cooling systems. This represents a significant 
    improvement over previous models and should appeal to developers and power users."""
    
    summary, source = summarize(test_title, test_text, "hardware")
    print(f"Summary ({source}): {summary}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    test_summarization()