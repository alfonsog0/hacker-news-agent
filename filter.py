# filter.py
TECH_KEYWORDS = {
    "ai": [" ai", "gpt", " llm", "openai", "anthropic", "llama", "agent", " rag "],
    "infra": ["aws", " gcp", " azure", "kubernetes", "docker", "serverless", "latency"],
    "security": ["cve", " rce", " xss", "security", "breach", "privacy", "encryption", " cisa"],
    "devtools": ["compiler", "sdk", " api", "framework", "typescript", "python", " rust ", " go "],
    "data": ["postgres", " database", " vector", "faiss", "weaviate", "qdrant", "spark"],
    "hardware": ["nvidia", " gpu", " chip", "arm ", "riscv", " tsmc", " wafer"],
    "web": ["web ", "browser", "css", "html", " http", " wasm"],
}

def tag_topics(title: str):
    t = f" {title.lower()} "
    tags = []
    for tag, kws in TECH_KEYWORDS.items():
        if any(k in t for k in kws):
            tags.append(tag)
    return tags

def is_tech(title: str) -> bool:
    return len(tag_topics(title)) > 0
