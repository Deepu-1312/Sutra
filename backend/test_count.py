import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db, query_df
import h3

init_db()
df = query_df("SELECT lat, lon FROM incidents WHERE lat IS NOT NULL AND lon IS NOT NULL")
print(f"Fetched {len(df)} incidents.", flush=True)

# Map to H3
counts_map = {}
for idx, row in df.iterrows():
    try:
        h = h3.latlng_to_cell(row['lat'], row['lon'], 8)
        counts_map[h] = counts_map.get(h, 0) + 1
    except Exception:
        continue

print(f"Number of unique H3 cells: {len(counts_map)}", flush=True)
