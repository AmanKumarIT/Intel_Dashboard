import urllib.request
import json

URLS = [
    'http://127.0.0.1:8000/api/overview/',
    'http://127.0.0.1:8000/api/brands/'
]

for url in URLS:
    print(f"Testing {url}...")
    try:
        req = urllib.request.urlopen(url, timeout=5)
        print(f"STATUS: {req.getcode()}")
        print(f"BODY: {req.read().decode('utf-8')}")
    except Exception as e:
        print(f"FAILED: {e}")
        if hasattr(e, 'read'):
            content = e.read().decode('utf-8')
            print(f"ERROR CONTENT (first 500 chars): {content[:500]}")
    print("-" * 20)
