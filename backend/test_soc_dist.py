import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db, query_df
init_db()

sql = """
    SELECT ps_jurisdiction as ps, COUNT(*) as crime_count 
    FROM incidents 
    WHERE district = ? 
    GROUP BY ps_jurisdiction
"""
df = query_df(sql, ["Bengaluru City"])
print("Columns with district:", list(df.columns))
if not df.empty:
    print("First row with district:", df.iloc[0].to_dict())
else:
    print("DataFrame with district is empty!")
