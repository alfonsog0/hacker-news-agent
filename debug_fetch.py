#!/usr/bin/env python3
"""
debug_fetch.py - Test article fetching with sample URLs
"""
from fetch import fetch_article_text
import requests

# Sample URLs from recent HN stories
test_urls = [
    "https://blog.frame.work/im-spoiled-by-apple-silicon-but-still-love-framework/",
    "https://kristoff.it/blog/zig-feels-more-practical-than-rust-for-real-world-cli-tools/",
    "https://planetscale.com/blog/planetscale-for-postgres-is-now-ga",
    "https://blogs.nvidia.com/blog/openai-partnership/",
    # HN discussion fallback
    "https://news.ycombinator.com/item?id=41641838"
]

def debug_url(url):
    print(f"\n=== Testing: {url} ===")
    try:
        # Test basic connectivity
        r = requests.head(url, timeout=(2, 5))
        print(f"Status: {r.status_code}")
        print(f"Content-Type: {r.headers.get('Content-Type', 'None')}")
        
        # Test article extraction
        text = fetch_article_text(url)
        if text:
            print(f"✅ Extracted {len(text)} characters")
            print(f"Preview: {text[:200]}...")
        else:
            print("❌ No content extracted")
            
        # Try with longer timeout
        print("Trying with longer timeout...")
        r2 = requests.get(url, timeout=(10, 30))
        print(f"With longer timeout: {len(r2.text)} chars of HTML")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    for url in test_urls:
        debug_url(url)