import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db, query_df
init_db()
df = query_df("SELECT ps_jurisdiction as ps, COUNT(*) as crime_count FROM incidents GROUP BY ps_jurisdiction")
print("Columns:", list(df.columns))
print("First row:", df.iloc[0].to_dict())
