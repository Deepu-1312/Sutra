import sys
sys.path.insert(0, 'D:/SUTRA/backend')
import time
import h3
import numpy as np
import libpysal
from esda.getisord import G_Local
from esda.moran import Moran_Local
from app.core.database import init_db, query_df

init_db()
print("Fetching incidents...")
df = query_df("SELECT lat, lon FROM incidents WHERE lat IS NOT NULL AND lon IS NOT NULL")
print(f"Fetched {len(df)} incidents.")

# Map to H3
counts_map = {}
for idx, row in df.iterrows():
    try:
        h = h3.latlng_to_cell(row['lat'], row['lon'], 8)
        counts_map[h] = counts_map.get(h, 0) + 1
    except Exception:
        continue

print(f"Number of unique H3 cells: {len(counts_map)}")

# Let's see how long KNN and G_Local take
h3_indices = list(counts_map.keys())
counts = [counts_map[h] for h in h3_indices]
centroids = [h3.cell_to_latlng(h) for h in h3_indices]

t0 = time.time()
coords = np.array(centroids)
y = np.array(counts, dtype=float)
k_neighbors = min(6, len(h3_indices) - 1)
print("Building KNN weights...")
w = libpysal.weights.KNN.from_array(coords, k=k_neighbors)
print(f"KNN built in {time.time() - t0:.2f}s")

t0 = time.time()
print("Running G_Local with permutations=99...")
gi = G_Local(y, w, transform='R', star=True, permutations=99)
print(f"G_Local done in {time.time() - t0:.2f}s")

t0 = time.time()
print("Running Moran_Local with permutations=99...")
lm = Moran_Local(y, w, permutations=99)
print(f"Moran_Local done in {time.time() - t0:.2f}s")
