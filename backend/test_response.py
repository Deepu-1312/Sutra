import urllib.request, urllib.parse, json

BASE = "http://127.0.0.1:8001"
cases = ['RING-000/2026-KOR', 'WAVE-001/2026-KOR', 'EH1-W0I00/2026-JAY', 'ANOM-001/2026-KLB']

for fir in cases:
    encoded = urllib.parse.quote(fir, safe="")
    print(f"\n======== CASE: {fir} ========")
    for endpoint in ['timeline', 'similar', 'leads']:
        try:
            r = urllib.request.urlopen(f"{BASE}/api/decision_support/{endpoint}?fir_no={encoded}")
            d = json.loads(r.read())
            if 'result' in d:
                res = d['result']
                if isinstance(res, dict):
                    # count items safely
                    for k, v in res.items():
                        if isinstance(v, list):
                            print(f"  {endpoint} -> {k} length: {len(v)}")
                elif isinstance(res, list):
                    print(f"  {endpoint} list length: {len(res)}")
        except Exception as e:
            if hasattr(e, 'read'):
                print(f"  {endpoint} FAILED: {e.code} - {e.read().decode()}")
            else:
                print(f"  {endpoint} FAILED: {e}")
