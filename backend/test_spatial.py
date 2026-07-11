import urllib.request, urllib.parse, json

BASE = "http://127.0.0.1:8000"

try:
    r = urllib.request.urlopen(f"{BASE}/api/spatial/hotspots?resolution=8")
    d = json.loads(r.read())
    print("Spatial hotspots OK:", len(d['result']))
except Exception as e:
    print("Spatial hotspots FAILED:", e)
    if hasattr(e, 'read'):
        print("Error Details:", e.read().decode())
