"""Check ANOM incident and column names."""
import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db, query_df
init_db()

# Check ANOM exists
df = query_df("SELECT fir_no, crime_head, district, ps_jurisdiction FROM incidents WHERE fir_no LIKE 'ANOM%'")
print("ANOM incidents:")
print(df.to_string())

# Check column names of incidents table
cols_df = query_df("SELECT * FROM incidents LIMIT 1")
print("\nColumn names:")
print(list(cols_df.columns))
