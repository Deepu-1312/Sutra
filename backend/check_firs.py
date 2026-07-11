"""Check what planted FIR numbers exist in the DB."""
import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db, query_df

init_db()

for prefix in ['RING', 'WAVE', 'EH1', 'EH2', 'ANOM']:
    df = query_df(f"SELECT fir_no FROM incidents WHERE fir_no LIKE '{prefix}%' LIMIT 3")
    if not df.empty:
        print(f"{prefix}: {df['fir_no'].tolist()}")
    else:
        print(f"{prefix}: NO DATA FOUND")
