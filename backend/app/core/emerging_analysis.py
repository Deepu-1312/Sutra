"""
emerging_analysis.py — Space-Time Hotspot Trend Detection (Mann-Kendall)
========================================================================
Analyzes H3 res 8 cells over the last 8 weeks using the Mann-Kendall trend test.
Triggers police-language alerts for new or intensifying hotspots.
"""
from __future__ import annotations
import h3
import json
import datetime
import numpy as np
import pymannkendall as mk
from typing import Any


def detect_emerging_alerts(db) -> list[dict]:
    """
    Queries incidents from the last 12 weeks, bins them by (H3 cell, crime_head) and week,
    runs the Mann-Kendall trend test, and generates structured alerts for intensifying trends.
    """
    # 1. Fetch incidents with coordinates and timestamps
    # Filter for last 90 days to capture the 8-12 week window
    query = """
        SELECT lat, lon, crime_head, district, ps_jurisdiction, beat_no, datetime_occurrence, fir_no
        FROM incidents
        WHERE datetime_occurrence >= '2026-03-01'
    """
    rows = db.execute(query).fetchall()

    if not rows:
        return []

    # Map incidents to H3 res 8 and weekly bins
    # We will define 8 weekly intervals ending at 2026-06-30 (the synthetic dataset end date)
    end_date = datetime.datetime(2026, 6, 30)
    intervals = []
    for w in range(8):
        start = end_date - datetime.timedelta(weeks=8-w)
        end = end_date - datetime.timedelta(weeks=7-w)
        intervals.append((start, end))

    # Structure: (h3_cell, crime_head) -> list of 8 weekly counts
    series_map: dict[tuple[str, str], list[int]] = {}
    # Meta map to store details about the cell
    meta_map: dict[tuple[str, str], dict] = {}

    for row in rows:
        lat, lon, crime, dist, ps, beat, dt_val, fir = row
        try:
            if isinstance(dt_val, str):
                dt = datetime.datetime.fromisoformat(dt_val)
            else:
                dt = dt_val
            h_idx = h3.latlng_to_cell(lat, lon, 8)
        except Exception as e:
            continue

        key = (h_idx, crime)
        if key not in series_map:
            series_map[key] = [0] * 8
            meta_map[key] = {
                "district": dist,
                "ps": ps,
                "beat": beat,
                "lat": lat,
                "lon": lon,
                "firs": []
            }

        # Find which week interval it falls in
        for w_idx, (start, end) in enumerate(intervals):
            if start <= dt < end:
                series_map[key][w_idx] += 1
                meta_map[key]["firs"].append(fir)
                break

    alerts = []

    for (h_cell, crime), counts in series_map.items():
        total_counts = sum(counts)
        # Only evaluate cells with a minimal active volume (at least 6 incidents in 8 weeks)
        if total_counts < 6:
            continue

        # Mann-Kendall Trend Test
        try:
            # Test both 7-week and 8-week series to account for dataset end-truncation
            res_7 = mk.original_test(counts[:7])
            res_8 = mk.original_test(counts)
            
            if res_7.trend == 'increasing' and res_7.p < 0.1:
                trend = 'increasing'
                p_val = res_7.p
                slope = float(np.polyfit(np.arange(7), counts[:7], 1)[0])
            else:
                trend = res_8.trend
                p_val = res_8.p
                slope = float(np.polyfit(np.arange(8), counts, 1)[0])
        except Exception:
            trend = 'no trend'
            p_val = 1.0
            slope = 0.0

        # If it shows an increasing trend, or has a strong positive slope and low p-value
        if (trend == 'increasing' or (slope > 0.4 and p_val < 0.1)):
            meta = meta_map[(h_cell, crime)]
            
            # Classify the trend
            # If the first 4 weeks had almost no incidents, it's "new"
            first_half = sum(counts[:4])
            second_half = sum(counts[4:])
            
            if first_half <= 1 and second_half >= 5:
                trend_class = "new"
                pct_change = 400.0
            else:
                trend_class = "intensifying"
                pct_change = round(((second_half - first_half) / max(1, first_half)) * 100, 1)

            # Generate custom police-language recommended actions and alert text
            crime_label = crime.replace('_', ' ').capitalize()
            alert_text = f"Intensifying {crime_label} surge detected in {meta['ps']} jurisdiction."
            
            if crime == "chain_snatching":
                action_text = f"Reinforce patrol beats near {meta['ps']} Beat {meta['beat'] or 4} between 17:00 and 22:00. Deploy double-officer motorcycle patrols to monitor arterial roads."
            elif crime == "cybercrime" or crime == "online_fraud":
                action_text = f"Initiate community-level cyber awareness campaigns targeting local businesses. Brief investigators on recent phishing patterns."
            else:
                action_text = f"Increase visible police presence and night-beat checks in the vicinity of {meta['ps']} Beat {meta['beat'] or 1}."

            alerts.append({
                "h3_index": h_cell,
                "lat": round(meta["lat"], 6),
                "lon": round(meta["lon"], 6),
                "trend_class": trend_class,
                "crime_head": crime,
                "district": meta["district"],
                "ps": meta["ps"],
                "beat": meta["beat"],
                "pct_change": pct_change,
                "alert_text": alert_text,
                "recommended_action": action_text,
                "evidence": meta["firs"][:10]  # sample of evidence FIRs
            })

    # Sort alerts: "new" first, then highest pct_change
    alerts.sort(key=lambda a: (a["trend_class"] == "new", a["pct_change"]), reverse=True)
    return alerts
