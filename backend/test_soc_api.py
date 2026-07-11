import urllib.request, urllib.parse, json

BASE = "http://127.0.0.1:8000"

for url in [
    f"{BASE}/api/sociology/correlation?district=Bengaluru+City",
    f"{BASE}/api/sociology/correlation"
]:
    try:
        r = urllib.request.urlopen(url)
        d = json.loads(r.read())
        print(f"URL {url} OK:", list(d.keys()))
    except Exception as e:
        print(f"URL {url} FAILED:", e)
        if hasattr(e, 'read'):
            print("Error body:", e.read().decode())
