import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db, query_df

init_db()

# Query matching fir_no
for p in ['RING%', 'WAVE%', 'EH%', 'ANOM%']:
    df = query_df("SELECT fir_no, district, crime_head FROM incidents WHERE fir_no LIKE ?", [p])
    print(f"Pattern {p}: count = {len(df)}")
    if len(df) > 0:
        print("Sample:", df['fir_no'].tolist()[:5])
