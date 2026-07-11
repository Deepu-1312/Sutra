import urllib.request
try:
    r = urllib.request.urlopen("http://127.0.0.1:8001/api/decision_support/timeline?fir_no=RING-000%2F2026-KOR", timeout=2)
    print("STATUS: RUNNING", r.getcode())
except Exception as e:
    print("STATUS: DOWN", e)
