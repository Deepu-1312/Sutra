"""Quick test of new API endpoints."""
import urllib.request
import urllib.parse
import json

BASE = "http://127.0.0.1:8000"

def test(path, label):
    try:
        r = urllib.request.urlopen(BASE + path)
        d = json.loads(r.read())
        print(f"[OK] {label}")
        if "result" in d:
            res = d["result"]
            if isinstance(res, dict):
                for k, v in res.items():
                    if isinstance(v, list):
                        print(f"  {k}: {len(v)} items")
                        if v and isinstance(v[0], dict):
                            print(f"    sample keys: {list(v[0].keys())}")
                    else:
                        print(f"  {k}: {type(v).__name__}")
        return True
    except Exception as e:
        print(f"[FAIL] {label}: {e}")
        return False

print("=== SOCIOLOGY ENDPOINTS ===")
test("/api/sociology/correlation?district=Bengaluru+City", "Correlations")
test("/api/sociology/theory?district=Bengaluru+City", "Theory Overlay")

print("\n=== DECISION SUPPORT ENDPOINTS ===")
ring_fir = urllib.parse.quote("RING-000/2026-KOR", safe="")
test(f"/api/decision_support/timeline?fir_no={ring_fir}", "Timeline (Ring Case)")
test(f"/api/decision_support/similar?fir_no={ring_fir}", "Similar Cases (Ring)")
test(f"/api/decision_support/leads?fir_no={ring_fir}", "Leads (Ring)")

print("\n=== WAVE / EMERGING CASES ===")
wave_fir = urllib.parse.quote("WAVE-001/2026-KOR", safe="")
test(f"/api/decision_support/timeline?fir_no={wave_fir}", "Timeline (Wave)")
test(f"/api/decision_support/similar?fir_no={wave_fir}", "Similar Cases (Wave)")
test(f"/api/decision_support/leads?fir_no={wave_fir}", "Leads (Wave)")
print("\nDone.")
