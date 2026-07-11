"""
spatial.py — Spatial Hotspot Analysis Endpoint
==============================================
Provides Getis-Ord Gi* and Local Moran's I (LISA) overlays on H3 Hexagons.
"""
from __future__ import annotations
from fastapi import APIRouter, Query, Depends
from typing import Optional
from app.core.database import query_df
from app.core.spatial_stats import compute_spatial_stats
from app.core.envelope import wrap

router = APIRouter(prefix="/api/spatial", tags=["spatial"])


@router.get("/hotspots")
def get_spatial_hotspots(
    district: Optional[str] = None,
    crime_head: Optional[str] = None,
    resolution: int = Query(8, ge=5, le=10)
):
    """
    Computes spatial hotspots using Getis-Ord Gi* and Local Moran's I.
    Aggregates filtered incidents to H3 hexagon cells and runs esda statistics.
    """
    clauses = ["lat IS NOT NULL", "lon IS NOT NULL"]
    params = []
    if district:
        clauses.append("district = ?")
        params.append(district)
    if crime_head:
        clauses.append("crime_head = ?")
        params.append(crime_head)

    where = " AND ".join(clauses)
    sql = f"SELECT lat, lon, fir_no FROM incidents WHERE {where}"
    
    df = query_df(sql, params)
    incidents = df.to_dict(orient="records")

    cells = compute_spatial_stats(incidents, h3_resolution=resolution)

    # Filter/evidence summary
    active_count = len(cells)
    hot_count = sum(1 for c in cells if c["significance"] == "hot")

    return wrap(
        result=cells,
        method="Getis-Ord Gi* & Local Moran's I (esda)",
        evidence=[
            f"Analyzed {len(incidents)} incidents",
            f"Active H3 cells (res {resolution}): {active_count}",
            f"Significant hotspots: {hot_count}"
        ],
        action_text="Reinforce police patrol beats overlaying red hotspot cells showing Gi* z-score > 1.96.",
        confidence="z > 1.96 (p < 0.05)",
    )
