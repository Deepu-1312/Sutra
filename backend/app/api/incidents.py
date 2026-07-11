"""
incidents.py — Incident Queries + Ingestion Endpoint
======================================================
Basic CRUD + the headline ingestion showcase (C1).
"""
from __future__ import annotations
import os
import shutil
from fastapi import APIRouter, UploadFile, File, Query, Depends
from typing import Optional

from app.core.database import get_db, query_df, table_count
from app.core.ingestor import ingest_file
from app.core.envelope import wrap
from app.core.logger import create_audit_entry
from app.api.auth import get_current_user
from app.config import DATA_DIR

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("/")
def get_incidents(
    district: Optional[str] = None,
    ps: Optional[str] = None,
    crime_head: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    limit: int = Query(5000, le=50000),
):
    """Fetch incidents with optional filters."""
    clauses = []
    params = []
    if district:
        clauses.append("district = ?")
        params.append(district)
    if ps:
        clauses.append("ps_jurisdiction = ?")
        params.append(ps)
    if crime_head:
        clauses.append("crime_head = ?")
        params.append(crime_head)
    if date_from:
        clauses.append("datetime_occurrence >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("datetime_occurrence <= ?")
        params.append(date_to)

    where = " AND ".join(clauses) if clauses else "1=1"
    sql = f"SELECT * FROM incidents WHERE {where} ORDER BY datetime_occurrence DESC LIMIT ?"
    params.append(limit)

    df = query_df(sql, params)
    records = df.to_dict(orient="records")

    return wrap(
        result={"incidents": records, "count": len(records)},
        method="SQL query with filters",
        evidence=[f"Total incidents in DB: {table_count('incidents')}"],
    )


@router.get("/stats")
def get_stats():
    """Summary statistics for the dashboard."""
    db = get_db()
    total = table_count("incidents")
    by_district = query_df(
        "SELECT district, COUNT(*) as count FROM incidents GROUP BY district ORDER BY count DESC"
    ).to_dict(orient="records")
    by_crime = query_df(
        "SELECT crime_head, COUNT(*) as count FROM incidents GROUP BY crime_head ORDER BY count DESC LIMIT 15"
    ).to_dict(orient="records")
    by_status = query_df(
        "SELECT investigation_status, COUNT(*) as count FROM incidents GROUP BY investigation_status"
    ).to_dict(orient="records")

    return wrap(
        result={
            "total_incidents": total,
            "by_district": by_district,
            "by_crime_head": by_crime,
            "by_status": by_status,
            "total_accused": table_count("accused"),
            "total_pois": table_count("pois"),
        },
        method="Aggregate statistics",
    )


@router.get("/districts")
def get_districts():
    """Get distinct districts with counts."""
    df = query_df("SELECT district, COUNT(*) as count FROM incidents GROUP BY district ORDER BY count DESC")
    return df.to_dict(orient="records")


@router.get("/stations")
def get_stations(district: str):
    """Get stations for a given district."""
    df = query_df(
        "SELECT ps_jurisdiction, COUNT(*) as count FROM incidents WHERE district = ? GROUP BY ps_jurisdiction ORDER BY count DESC",
        [district]
    )
    return df.to_dict(orient="records")


@router.post("/ingest")
async def ingest_excel(file: UploadFile = File(...)):
    """
    Ingest a messy Excel/CSV file → clean, map, insert, return quality report.
    This is the demo's opening punch (C1).
    """
    # Save uploaded file
    os.makedirs(DATA_DIR, exist_ok=True)
    dest = os.path.join(DATA_DIR, file.filename)
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)

    db = get_db()
    report = ingest_file(dest, db)

    # Audit log
    try:
        create_audit_entry("system", "system", "ingest_excel", file.filename, db)
    except Exception:
        pass

    return wrap(
        result=report,
        method="Excel/CSV Ingestion Pipeline",
        evidence=[f"File: {file.filename}", f"Rows inserted: {report['rows_inserted']}"],
        action_text=f"Ingested {report['rows_inserted']} records from {file.filename}. Review flagged rows ({report['rows_flagged']}) for missing geocodes.",
        action_basis="Automated data quality pipeline with PS→centroid geocoding fallback.",
    )


@router.get("/geojson")
def incidents_geojson(
    district: Optional[str] = None,
    crime_head: Optional[str] = None,
    limit: int = Query(10000, le=50000),
):
    """Return incidents as GeoJSON for map rendering."""
    clauses = []
    params = []
    if district:
        clauses.append("district = ?")
        params.append(district)
    if crime_head:
        clauses.append("crime_head = ?")
        params.append(crime_head)

    where = " AND ".join(clauses) if clauses else "1=1"
    sql = f"SELECT fir_no, crime_head, district, ps_jurisdiction, beat_no, lat, lon, datetime_occurrence, property_value FROM incidents WHERE {where} LIMIT ?"
    params.append(limit)
    df = query_df(sql, params)

    features = []
    for _, r in df.iterrows():
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
            "properties": {
                "fir_no": r["fir_no"],
                "crime_head": r["crime_head"],
                "district": r["district"],
                "ps": r["ps_jurisdiction"],
                "beat": int(r["beat_no"]) if r["beat_no"] else None,
                "datetime": str(r["datetime_occurrence"]),
                "value": r["property_value"],
            },
        })

    return {"type": "FeatureCollection", "features": features}
