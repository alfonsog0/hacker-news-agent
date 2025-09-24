# fetch.py
import re, requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
import trafilatura

UA = {"User-Agent": "HN-Agent/0.1 (+github.com/alfonsog0)"}

def _readability_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for bad in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        bad.decompose()
    text = "\n".join(p.get_text(" ", strip=True) for p in soup.find_all("p"))
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text

@retry(stop=stop_after_attempt(2), wait=wait_fixed(0.5))
def fetch_article_text(url: str, max_chars: int = 8000) -> str | None:
    r = requests.get(url, headers=UA, timeout=(2, 5), allow_redirects=True)
    ctype = r.headers.get("Content-Type", "")
    if "text/html" not in ctype:
        return None
    html = r.text
    # Try trafilatura first
    extracted = trafilatura.extract(html, include_comments=False, include_tables=False, no_fallback=False)
    txt = (extracted or "").strip()
    if not txt or len(txt) < 500:
        txt = _readability_text(html)
    if not txt or len(txt) < 300:
        return None
    return txt[:max_chars]
