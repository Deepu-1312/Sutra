import urllib.request, urllib.parse, json

BASE = "http://127.0.0.1:8000"

try:
    r = urllib.request.urlopen(f"{BASE}/api/decision_support/leads?fir_no=RING-000%2F2026-KOR")
    d = json.loads(r.read())
    print("Leads OK:", len(d['result']['leads']))
except Exception as e:
    print("Leads FAILED:", e)
    if hasattr(e, 'read'):
        print("Error Details:", e.read().decode())
