import urllib.request, urllib.parse, json

BASE = "http://127.0.0.1:8000"

endpoints = [
    ("/api/sociology/correlation?district=Bengaluru+City", "Sociology Correlation"),
    ("/api/sociology/theory?district=Bengaluru+City", "Sociology Theory"),
    ("/api/decision_support/timeline?fir_no=RING-000%2F2026-KOR", "Decision Support Timeline"),
    ("/api/decision_support/similar?fir_no=RING-000%2F2026-KOR", "Decision Support Similar"),
    ("/api/validation/metrics", "Validation Metrics"),
    ("/api/risk_terrain/surface?district=Bengaluru+City&crime_head=chain_snatching", "Risk Terrain Surface"),
    ("/api/deployment/plan?district=Bengaluru+City&crime_head=chain_snatching", "Deployment Plan")
]

for url, name in endpoints:
    try:
        r = urllib.request.urlopen(f"{BASE}{url}")
        d = json.loads(r.read())
        print(f"[OK] {name}: keys = {list(d.keys())}")
    except Exception as e:
        print(f"[FAIL] {name}: {e}")
        if hasattr(e, 'read'):
            try:
                print("Error Details:", e.read().decode())
            except Exception:
                pass
