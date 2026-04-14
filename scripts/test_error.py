import urllib.request
try:
    req = urllib.request.urlopen('http://127.0.0.1:8000/api/overview/', timeout=2)
    print("SUCCESS")
except Exception as e:
    print(f"FAILED: {e}")
    if hasattr(e, 'read'):
        print(e.read().decode('utf-8'))
