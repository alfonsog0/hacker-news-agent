# # fetch.py
# import re, requests
# from bs4 import BeautifulSoup
# from tenacity import retry, stop_after_attempt, wait_fixed
# import trafilatura

# UA = {"User-Agent": "HN-Agent/0.1 (+github.com/alfonsog0)"}

# def _readability_text(html: str) -> str:
#     soup = BeautifulSoup(html, "lxml")
#     for bad in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
#         bad.decompose()
#     text = "\n".join(p.get_text(" ", strip=True) for p in soup.find_all("p"))
#     text = re.sub(r"\n{3,}", "\n\n", text).strip()
#     return text

# @retry(stop=stop_after_attempt(2), wait=wait_fixed(0.5))
# def fetch_article_text(url: str, max_chars: int = 8000) -> str | None:
#     r = requests.get(url, headers=UA, timeout=(2, 5), allow_redirects=True)
#     ctype = r.headers.get("Content-Type", "")
#     if "text/html" not in ctype:
#         return None
#     html = r.text
#     # Try trafilatura first
#     extracted = trafilatura.extract(html, include_comments=False, include_tables=False, no_fallback=False)
#     txt = (extracted or "").strip()
#     if not txt or len(txt) < 500:
#         txt = _readability_text(html)
#     if not txt or len(txt) < 300:
#         return None
#     return txt[:max_chars]


#### IMPROVED VERSION FOR:
'''
Key Findings from debug_fetch.py:
DNS failure: blog.frame.work doesn't resolve
404 errors: Most URLs are stale/moved
Extraction works: When content exists, we get 362-1567 characters
HN comments work: The HN URL extracted 1567 chars successfully
'''

# fetch.py - IMPROVED VERSION
import re, requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
import trafilatura
import logging

# Better user agent
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}

logger = logging.getLogger(__name__)

def _readability_text(html: str) -> str:
    """Extract text using BeautifulSoup as fallback"""
    soup = BeautifulSoup(html, "lxml")
    
    # Remove unwanted elements
    for bad in soup(["script", "style", "noscript", "header", "footer", "nav", "aside", "iframe", "form"]):
        bad.decompose()
    
    # Try to find main content areas first
    main_selectors = ['main', 'article', '.content', '.post', '.entry', '#content']
    main_content = None
    for selector in main_selectors:
        main_content = soup.select_one(selector)
        if main_content:
            break
    
    # Use main content if found, otherwise use body
    content_area = main_content or soup.find('body') or soup
    
    # Extract paragraphs and headings
    elements = content_area.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'div'], string=True)
    text_parts = []
    
    for elem in elements:
        text = elem.get_text(" ", strip=True)
        if len(text) > 30:  # Only include substantial text
            text_parts.append(text)
    
    text = "\n\n".join(text_parts)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    
    # Clean up common artifacts
    text = re.sub(r"Cookie.*?Accept", "", text, flags=re.IGNORECASE)
    text = re.sub(r"Subscribe.*?newsletter", "", text, flags=re.IGNORECASE)
    
    return text

@retry(stop=stop_after_attempt(3), wait=wait_fixed(1))
def fetch_article_text(url: str, max_chars: int = 8000) -> str | None:
    """Fetch and extract article text with robust fallbacks"""
    
    try:
        # Better timeout and headers
        r = requests.get(
            url, 
            headers=UA, 
            timeout=(10, 30),  # 10s connect, 30s total
            allow_redirects=True,
            verify=False  # Some sites have SSL issues
        )
        
        # Check content type
        ctype = r.headers.get("Content-Type", "").lower()
        
        # Skip non-HTML content
        if not any(x in ctype for x in ["text/html", "text/plain", "application/xhtml"]):
            logger.debug(f"Skipping non-HTML content: {ctype}")
            return None
            
        # Check for reasonable content length
        if len(r.text) < 500:
            logger.debug(f"Content too short: {len(r.text)} chars")
            return None
            
        html = r.text
        
        # Method 1: Try trafilatura (best for articles)
        extracted = trafilatura.extract(
            html, 
            include_comments=False, 
            include_tables=False, 
            no_fallback=False,
            favor_precision=True,
            deduplicate=True
        )
        
        if extracted and len(extracted.strip()) >= 200:
            logger.debug(f"Trafilatura extracted {len(extracted)} chars")
            return extracted.strip()[:max_chars]
        
        # Method 2: Custom readability extraction
        text = _readability_text(html)
        if text and len(text.strip()) >= 150:
            logger.debug(f"Readability extracted {len(text)} chars")
            return text.strip()[:max_chars]
        
        # Method 3: Last resort - just get all text
        soup = BeautifulSoup(html, "lxml")
        for bad in soup(["script", "style", "header", "footer", "nav"]):
            bad.decompose()
        
        fallback_text = soup.get_text(" ", strip=True)
        fallback_text = re.sub(r"\s+", " ", fallback_text).strip()
        
        if len(fallback_text) >= 100:
            logger.debug(f"Fallback extracted {len(fallback_text)} chars")
            return fallback_text[:max_chars]
        
        logger.debug("No extraction method succeeded")
        return None
        
    except requests.exceptions.Timeout:
        logger.debug(f"Timeout fetching {url}")
        return None
    except requests.exceptions.RequestException as e:
        logger.debug(f"Request failed for {url}: {e}")
        return None
    except Exception as e:
        logger.debug(f"Unexpected error fetching {url}: {e}")
        return None

def test_extraction():
    """Quick test function"""
    test_urls = [
        "https://blog.frame.work/im-spoiled-by-apple-silicon-but-still-love-framework/",
        "https://kristoff.it/blog/zig-feels-more-practical-than-rust-for-real-world-cli-tools/"
    ]
    
    for url in test_urls:
        print(f"\nTesting: {url}")
        text = fetch_article_text(url)
        if text:
            print(f"✅ Success: {len(text)} chars")
            print(f"Preview: {text[:200]}...")
        else:
            print("❌ Failed")

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    test_extraction()

