import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fetch import fetch_article_text
import logging
logging.basicConfig(level=logging.DEBUG)

test_urls = [
    'https://news.ycombinator.com/item?id=41641838',
    'https://httpbin.org/html',
    'https://example.com',
]

for url in test_urls:
    print(f'\n=== Testing: {url} ===')
    text = fetch_article_text(url)
    if text:
        print(f'Success: {len(text)} chars')
        print(f'Preview: {text[:150]}...')
    else:
        print('No content extracted')
