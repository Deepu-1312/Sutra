"""Query live API to find actual RING FIR numbers."""
import urllib.request, urllib.parse, json

BASE = "http://127.0.0.1:8000"

try:
    r = urllib.request.urlopen(f"{BASE}/api/incidents/?limit=10")
    d = json.loads(r.read())
    print("Incidents response keys:", d.keys())
    if 'items' in d:
        print("Sample items FIRs:", [x.get('fir_no') for x in d['items']])
    elif isinstance(d, list):
        print("Sample list FIRs:", [x.get('fir_no') for x in d[:5]])
    else:
        print("Sample response:", str(d)[:200])
except Exception as e:
    print("Failed to get incidents:", e)

# Try direct API timeline with different FIR formats
for fir in ['RING-000/2026-YES', 'RING-000/2026-KOR', 'RING-001/2026-YES', 'WAVE-000/2026-KOR', 'WAVE-001/2026-KOR']:
    encoded = urllib.parse.quote(fir, safe="")
    try:
        r2 = urllib.request.urlopen(f"{BASE}/api/decision_support/timeline?fir_no={encoded}")
        d2 = json.loads(r2.read())
        print(f"OK {fir}")
    except Exception as e:
        print(f"FAIL {fir}: {e}")
