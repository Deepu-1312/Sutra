import duckdb
import threading
import time

conn = duckdb.connect(":memory:")
conn.execute("CREATE TABLE test (val INT)")
conn.execute("INSERT INTO test VALUES (1), (2), (3)")

def thread_func(name, val):
    # Create an independent cursor from the main connection
    cur = conn.cursor()
    cur.execute("SELECT val FROM test WHERE val = ?", [val])
    time.sleep(0.1) # simulate some work
    res = cur.fetchone()
    print(f"Thread {name}: expected {val}, got {res[0] if res else None}")

t1 = threading.Thread(target=thread_func, args=("A", 1))
t2 = threading.Thread(target=thread_func, args=("B", 2))

t1.start()
t2.start()
t1.join()
t2.join()
