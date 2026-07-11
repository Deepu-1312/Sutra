"""
decision_support.py — Investigator Decision Support Endpoints
=============================================================
Provides case timelines, similar-past-cases search (MO similarity), and suggested leads.
"""
from __future__ import annotations
import json
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.core.database import get_db, query_df
from app.core.envelope import wrap
from datetime import datetime, timedelta

# Helper constant for timelines
START_DATE = datetime(2025, 7, 1)

router = APIRouter(prefix="/api/decision_support", tags=["decision_support"])

@router.get("/timeline")
def get_timeline(
    fir_no: Optional[str] = Query(None, description="FIR Number to trace"),
    accused_id: Optional[str] = Query(None, description="Accused ID to trace")
):
    """
    Returns a chronological sequence of events for a case or an accused person.
    """
    timeline = []
    
    if fir_no:
        # Trace incident timeline
        try:
            df = query_df("SELECT * FROM incidents WHERE fir_no = ?", [fir_no])
        except Exception:
            df = None
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail="Incident not found")
        
        row = df.iloc[0].to_dict()  # Use dict for safe .get() access
        timeline.append({
            "date": str(row.get("datetime_occurrence", "")),
            "event": "Crime Occurred",
            "detail": f"Crime head: {str(row.get('crime_head', 'Unknown')).replace('_', ' ').capitalize()}",
            "type": "occurrence",
            "icon": "⚠️"
        })
        
        dt_reported = row.get("datetime_reported") or row.get("date_reported")
        if dt_reported:
            timeline.append({
                "date": str(dt_reported),
                "event": "FIR Registered",
                "detail": f"FIR No {row.get('fir_no', '')} filed at {row.get('ps_jurisdiction', '')}",
                "type": "registration",
                "icon": "📝"
            })
            
        # Get accused involved
        try:
            accused_ids = json.loads(row.get("accused_ids", "[]") or "[]") 
        except Exception:
            accused_ids = []
            
        for acc in accused_ids:
            try:
                acc_df = query_df("SELECT name, rowdy_sheeter FROM accused WHERE accused_id = ?", [acc])
            except Exception:
                acc_df = None
            if acc_df is not None and not acc_df.empty:
                acc_row = acc_df.iloc[0]
                timeline.append({
                    "date": str(row.get("datetime_occurrence", "")),
                    "event": "Suspect Linked",
                    "detail": f"Suspect {acc_row['name']} ({acc}) identified. Rowdy sheeter: {acc_row['rowdy_sheeter']}",
                    "type": "suspect",
                    "icon": "👤"
                })
                
        # Get linked financial transactions if accused have bank accounts
        if accused_ids:
            try:
                placeholders = ",".join(["?"] * len(accused_ids))
                txn_sql = f"""
                    SELECT t.*, a.name as owner_name 
                    FROM transactions t
                    JOIN financial_accounts f ON t.src_account = f.account_id OR t.dst_account = f.account_id
                    JOIN accused a ON f.owner_id = a.accused_id
                    WHERE f.owner_id IN ({placeholders})
                    ORDER BY t.ts ASC
                """
                txn_df = query_df(txn_sql, accused_ids)
            except Exception:
                txn_df = None
            if txn_df is not None and not txn_df.empty:
                for _, txn in txn_df.iterrows():
                    timeline.append({
                        "date": str(txn["ts"]),
                        "event": "Financial Transaction",
                        "detail": f"Rs {txn['amount']:,} transferred from {txn['src_account']} to {txn['dst_account']} (Linked to {txn['owner_name']})",
                        "type": "financial",
                        "icon": "💳"
                    })


    elif accused_id:
        # Trace suspect career timeline
        acc_sql = "SELECT * FROM accused WHERE accused_id = ?"
        acc_df = query_df(acc_sql, [accused_id])
        if acc_df.empty:
            raise HTTPException(status_code=404, detail="Accused not found")
        
        acc_row = acc_df.iloc[0]
        
        # Get all incidents linked to this accused
        # DuckDB lets us search within JSON array strings or we can load all and check.
        # But a simple LIKE search works since IDs are unique.
        sql = "SELECT * FROM incidents WHERE accused_ids LIKE ? ORDER BY datetime_occurrence ASC"
        inc_df = query_df(sql, [f'%"{accused_id}"%'])
        
        for _, row in inc_df.iterrows():
            timeline.append({
                "date": str(row["datetime_occurrence"]),
                "event": "Crime Linkage",
                "detail": f"Accused in FIR {row['fir_no']} ({row['crime_head']}) at {row['ps_jurisdiction']}",
                "type": "occurrence",
                "icon": "⚠️"
            })
            
        # Get financial transactions
        txn_sql = """
            SELECT t.* 
            FROM transactions t
            JOIN financial_accounts f ON t.src_account = f.account_id OR t.dst_account = f.account_id
            WHERE f.owner_id = ?
            ORDER BY t.ts ASC
        """
        txn_df = query_df(txn_sql, [accused_id])
        for _, txn in txn_df.iterrows():
            timeline.append({
                "date": str(txn["ts"]),
                "event": "Financial Transfer",
                "detail": f"Rs {txn['amount']:,} moved between {txn['src_account']} and {txn['dst_account']}",
                "type": "financial",
                "icon": "💸"
            })
            
        # Rowdy sheeter status
        if acc_row["rowdy_sheeter"]:
            timeline.append({
                "date": str(START_DATE if not inc_df.empty else datetime.now()), # approximation
                "event": "Rowdy Sheet Opened",
                "detail": f"Historical rowdy sheeter registry entry active for {acc_row['name']}",
                "type": "governance",
                "icon": "📕"
            })
            
    # Sort timeline by date
    timeline = sorted(timeline, key=lambda x: x["date"])
    
    return wrap(
        result={"timeline": timeline},
        method="Investigator Timeline Reconstruction",
        evidence=[f"Reconstructed timeline. Total events: {len(timeline)}"]
    )

@router.get("/similar")
def get_similar_cases(fir_no: str = Query(..., description="Target FIR to find matches for")):
    """
    Retrieves similar cases based on Modus Operandi (MO) tags and incident attributes.
    """
    try:
        df = query_df("SELECT * FROM incidents WHERE fir_no = ?", [fir_no])
    except Exception:
        df = None
    if df is None or df.empty:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    target = df.iloc[0].to_dict()
    try:
        target_mo = json.loads(target.get("mo_tags", "[]") or "[]")
    except Exception:
        target_mo = []
    
    # Query other cases by same crime_head; fall back to same district if none found
    try:
        all_df = query_df(
            "SELECT * FROM incidents WHERE fir_no != ? AND crime_head = ? LIMIT 200",
            [fir_no, target.get("crime_head", "")]
        )
    except Exception:
        all_df = None

    # Fallback: if no same crime_head matches, try same district
    if all_df is None or all_df.empty:
        try:
            all_df = query_df(
                "SELECT * FROM incidents WHERE fir_no != ? AND district = ? LIMIT 200",
                [fir_no, target.get("district", "")]
            )
        except Exception:
            all_df = None

    matches = []
    if all_df is None or all_df.empty:
        return wrap(
            result={"similar_cases": []},
            method="Modus Operandi Vector Similarity",
            evidence=["No comparable incidents found in dataset for this crime type/district."]
        )

    for _, row in all_df.iterrows():
        try:
            row_mo = json.loads(row["mo_tags"]) if row["mo_tags"] else []
        except Exception:
            row_mo = []
        
        # Calculate matching MO tags
        matching_mo = list(set(target_mo).intersection(set(row_mo)))
        
        # Similarity score calculation
        score = 0
        reasons = []
        
        if row["crime_head"] == target.get("crime_head"):
            score += 30
            reasons.append("Same crime category")
            
        for mo in matching_mo:
            score += 20
            reasons.append(f"Matching MO: {mo.replace('_', ' ')}")
            
        if row["district"] == target.get("district"):
            score += 10
            reasons.append("Same district")
            
        # Jitter/Distance proximity
        try:
            lat_diff = abs(row["lat"] - target.get("lat", 0))
            lon_diff = abs(row["lon"] - target.get("lon", 0))
            if lat_diff < 0.01 and lon_diff < 0.01:
                score += 20
                reasons.append("Spatial proximity (<1km)")
        except Exception:
            pass
            
        if score > 30: # Only include meaningful matches
            matches.append({
                "fir_no": row["fir_no"],
                "crime_head": row["crime_head"],
                "datetime": str(row.get("datetime_occurrence", "")),
                "ps_jurisdiction": row.get("ps_jurisdiction", ""),
                "property_value": row.get("property_value", 0),
                "similarity_score": min(100, score),
                "reasons": reasons,
                "mo_tags": row_mo
            })
            
    # Sort matches by score
    matches = sorted(matches, key=lambda x: x["similarity_score"], reverse=True)[:5]
    
    return wrap(
        result={"similar_cases": matches},
        method="Modus Operandi Vector Similarity Stub",
        evidence=[
            f"Target case MO tags: {target_mo}",
            f"Searched {len(all_df)} incidents under same crime head"
        ]
    )

@router.get("/leads")
def get_leads(fir_no: str = Query(..., description="Target FIR to suggest leads for")):
    """
    Suggests potential leads (network neighbors, near-repeat cells).
    """
    try:
        df = query_df("SELECT * FROM incidents WHERE fir_no = ?", [fir_no])
    except Exception:
        df = None
    if df is None or df.empty:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    target = df.iloc[0]
    
    # 1. Network leads: Find past co-accused of the accused in this incident
    try:
        accused_ids = json.loads(target["accused_ids"]) if target["accused_ids"] else []
    except Exception:
        accused_ids = []
        
    network_leads = []
    for acc_id in accused_ids:
        # Find incidents this accused was in
        try:
            co_df = query_df(
                "SELECT accused_ids, fir_no FROM incidents WHERE accused_ids LIKE ? AND fir_no != ?",
                [f'%"{acc_id}"%', fir_no]
            )
        except Exception:
            co_df = None
        
        if co_df is None or co_df.empty:
            continue
            
        co_accused_set = set()
        for _, row in co_df.iterrows():
            try:
                ids = json.loads(row["accused_ids"])
                for cid in ids:
                    if cid != acc_id:
                        co_accused_set.add(cid)
            except Exception:
                pass
                
        for co_id in list(co_accused_set)[:5]:  # Limit to avoid slowness
            try:
                name_df = query_df("SELECT name, rowdy_sheeter FROM accused WHERE accused_id = ?", [co_id])
            except Exception:
                name_df = None
            if name_df is not None and not name_df.empty:
                name_row = name_df.iloc[0]
                network_leads.append({
                    "lead_type": "Historical Co-offender Link",
                    "title": f"Associate: {name_row['name']} ({co_id})",
                    "detail": f"Linked via prior co-arrest histories with suspect {acc_id}. Rowdy sheeter: {name_row['rowdy_sheeter']}",
                    "confidence": "High"
                })

    # 2. Spatial Near-Repeat Leads: Burglary/Property crime within 400m/7days
    lat, lon = target["lat"], target["lon"]
    
    # Handle Timestamp or string datetime_occurrence
    try:
        dt_val = target["datetime_occurrence"]
        if isinstance(dt_val, str):
            target_time = datetime.fromisoformat(dt_val)
        else:
            target_time = dt_val.to_pydatetime() if hasattr(dt_val, 'to_pydatetime') else datetime(2026, 1, 1)
    except Exception:
        target_time = datetime(2026, 1, 1)
        
    t_start = (target_time - timedelta(days=7)).isoformat()
    t_end = (target_time + timedelta(days=7)).isoformat()
    
    # 400 meters is roughly 0.0036 degrees
    lat_min, lat_max = lat - 0.0036, lat + 0.0036
    lon_min, lon_max = lon - 0.0036, lon + 0.0036
    
    try:
        nr_df = query_df(
            """SELECT fir_no, crime_head, ps_jurisdiction, datetime_occurrence, accused_ids
               FROM incidents 
               WHERE fir_no != ? AND crime_head = ?
                 AND lat BETWEEN ? AND ? AND lon BETWEEN ? AND ?
                 AND datetime_occurrence BETWEEN ? AND ?""",
            [fir_no, target["crime_head"], lat_min, lat_max, lon_min, lon_max, t_start, t_end]
        )
    except Exception:
        nr_df = None
    
    spatial_leads = []
    if nr_df is not None and not nr_df.empty:
        for _, row in nr_df.iterrows():
            try:
                ids = json.loads(row["accused_ids"]) if row["accused_ids"] else []
            except Exception:
                ids = []
                
            suspects_str = ", ".join(ids) if ids else "Unknown"
            spatial_leads.append({
                "lead_type": "Near-Repeat Spatiotemporal Cluster",
                "title": f"Incident {row['fir_no']} ({row['crime_head']})",
                "detail": f"Occurred within 400m & 7d window. Known suspects in that case: {suspects_str}",
                "confidence": "Medium"
            })
        
    # Combine leads
    leads = network_leads + spatial_leads
    
    # Default fallbacks if no leads found
    if not leads:
        leads.append({
            "lead_type": "Modus Operandi Alert",
            "title": "Similar MO Patrol Route Suggestion",
            "detail": f"Scan recent hot beats in {target['ps_jurisdiction']} for matching MO tags.",
            "confidence": "Advisory"
        })
        
    return wrap(
        result={"leads": leads},
        method="Investigator Decision Support Leads Engine",
        evidence=[
            f"Suspect pool examined: {accused_ids}",
            f"Spatiotemporal search window: 400m radius / 14-day window"
        ]
    )

