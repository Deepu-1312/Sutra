import duckdb
import threading
import pandas as pd

_db_lock = threading.Lock()

class ThreadSafeWrapper:
    def __init__(self, obj, lock):
        self._obj = obj
        self._lock = lock

    def __getattr__(self, name):
        attr = getattr(self._obj, name)
        if callable(attr):
            def locked_method(*args, **kwargs):
                with self._lock:
                    res = attr(*args, **kwargs)
                    # Wrap any nested duckdb connections or relations
                    # Check class names as strings to be safe
                    cls_name = res.__class__.__name__
                    if "DuckDBPyConnection" in cls_name or "DuckDBPyRelation" in cls_name:
                        return ThreadSafeWrapper(res, self._lock)
                    return res
            return locked_method
        return attr

# Test it
conn = duckdb.connect(":memory:")
safe_conn = ThreadSafeWrapper(conn, _db_lock)

safe_conn.execute("CREATE TABLE test (val INT)")
safe_conn.execute("INSERT INTO test VALUES (1), (2), (3)")
df = safe_conn.execute("SELECT * FROM test").fetchdf()
print("DF count:", len(df))
print("One value:", safe_conn.execute("SELECT * FROM test").fetchone())
