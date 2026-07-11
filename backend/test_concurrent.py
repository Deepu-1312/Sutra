import urllib.request
import threading

BASE = "http://127.0.0.1:8001/api/decision_support/leads?fir_no=RING-000%2F2026-KOR"

results = []

def call_api(tid):
    try:
        r = urllib.request.urlopen(BASE)
        code = r.getcode()
        results.append((tid, code))
    except Exception as e:
        results.append((tid, str(e)))

threads = []
for i in range(15):
    t = threading.Thread(target=call_api, args=(i,))
    threads.append(t)

for t in threads:
    t.start()

for t in threads:
    t.join()

print("Results:")
for r in sorted(results):
    print(f"Thread {r[0]}: {r[1]}")
