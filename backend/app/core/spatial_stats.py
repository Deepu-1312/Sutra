"""
spatial_stats.py — Getis-Ord Gi* and Local Moran's I computations
==================================================================
Uses esda and libpysal to compute statistically significant hotspots.
Always aggregates to H3 resolution 8.
"""
from __future__ import annotations
import h3
import numpy as np
import libpysal
from esda.getisord import G_Local
from esda.moran import Moran_Local
from typing import Any, Optional


def compute_spatial_stats(
    incidents: list[dict],
    h3_resolution: int = 8
) -> list[dict]:
    """
    Given a list of incident dicts (each having 'lat' and 'lon'),
    aggregates them to H3 cells and computes Local Moran's I and Getis-Ord Gi*.
    """
    if not incidents:
        return []

    # 1. Aggregate incidents to H3 cells
    counts_map: dict[str, int] = {}
    for inc in incidents:
        lat = inc.get("lat")
        lon = inc.get("lon")
        if lat is not None and lon is not None:
            try:
                h_idx = h3.latlng_to_cell(lat, lon, h3_resolution)
                counts_map[h_idx] = counts_map.get(h_idx, 0) + 1
            except Exception:
                continue

    if not counts_map:
        return []

    # Convert to list
    h3_indices = list(counts_map.keys())
    counts = [counts_map[h] for h in h3_indices]

    # Calculate centroids
    centroids = []
    for h in h3_indices:
        lat, lon = h3.cell_to_latlng(h)
        centroids.append([lat, lon])

    n_cells = len(h3_indices)
    z_scores = [0.0] * n_cells
    p_values = [1.0] * n_cells
    significances = ["not_significant"] * n_cells
    cluster_types = ["NS"] * n_cells

    # 2. Compute spatial weights and esda statistics if we have enough cells
    # We need at least 4 cells to build a KNN weights matrix with k=min(3, n_cells-1)
    if n_cells >= 4:
        try:
            coords = np.array(centroids)
            y = np.array(counts, dtype=float)
            
            # KNN weights
            k_neighbors = min(6, n_cells - 1)
            w = libpysal.weights.KNN.from_array(coords, k=k_neighbors)
            
            # Getis-Ord Gi*
            gi = G_Local(y, w, transform='R', star=True)
            # Use z_sim and p_z_sim
            for idx in range(n_cells):
                z_scores[idx] = float(gi.z_sim[idx])
                p_values[idx] = float(gi.p_z_sim[idx])
                
                # Check significance (95% confidence)
                if p_values[idx] < 0.05:
                    if z_scores[idx] > 1.96:
                        significances[idx] = "hot"
                    elif z_scores[idx] < -1.96:
                        significances[idx] = "cold"

            # Local Moran's I (LISA)
            lm = Moran_Local(y, w)
            quadrants = {1: "HH", 2: "LH", 3: "LL", 4: "HL"}
            for idx in range(n_cells):
                p_sim = float(lm.p_sim[idx])
                if p_sim < 0.05:
                    cluster_types[idx] = quadrants.get(lm.q[idx], "NS")
        except Exception as e:
            # Fallback in case of singular matrices or math errors
            print(f"[spatial_stats] Error computing spatial statistics: {e}")

    # Build final list of cell statistics
    results = []
    for idx, h in enumerate(h3_indices):
        lat, lon = centroids[idx]
        
        # Calculate closed boundary for GeoJSON polygon [lon, lat]
        boundary_latlons = h3.cell_to_boundary(h)
        boundary = [[lon_val, lat_val] for lat_val, lon_val in boundary_latlons]
        boundary.append(boundary[0])  # close the loop

        results.append({
            "h3_index": h,
            "lat": lat,
            "lon": lon,
            "count": counts[idx],
            "z_score": round(z_scores[idx], 4),
            "p_value": round(p_values[idx], 4),
            "significance": significances[idx],
            "cluster_type": cluster_types[idx],
            "boundary": boundary
        })

    return results
