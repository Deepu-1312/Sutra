import json
import networkx as nx
from app.core.database import get_db
from app.core.network_stats import build_network_graph

# Canonical explainable scoring rules configuration.
# This config dictionary is fetched directly by the API to render on the Fairness Panel.
OFFENDER_SCORING_CONFIG = {
    "rules": [
        {
            "name": "Criminal History Frequency",
            "description": "Risk increases with the count of registered FIR cases where the individual is listed as an accused.",
            "max_points": 45,
            "formula": "min(45, number_of_cases * 15)"
        },
        {
            "name": "Rowdy Sheeter Designation",
            "description": "Assigned weight if the individual is on the police active rowdy sheet register (history of repeat visual offences/intimidation).",
            "max_points": 25,
            "formula": "25 if rowdy_sheeter == True else 0"
        },
        {
            "name": "Criminal Network Centrality",
            "description": "Derived from the link analysis graph. High betweenness centrality indicates the individual acts as a bridge (kingpin or coordinator).",
            "max_points": 30,
            "formula": "min(30, betweenness_centrality * 100)"
        },
        {
            "name": "Multi-Jurisdictional MO Recurrence",
            "description": "Calculates if the offender commits crimes across multiple police stations or has accounts linked to external transaction trails.",
            "max_points": 20,
            "formula": "min(20, unique_ps_count * 10)"
        }
    ],
    "strictly_excluded_features": [
        "caste", "religion", "socio_economic_status", "neighborhood_residence", "gender", "age"
    ]
}

def calculate_offender_scores(limit: int = 50):
    """
    Computes explainable, auditable risk scores for offenders based strictly on
    behavioral and network attributes. Returns scores along with active factor breakdowns.
    """
    db = get_db()
    
    # 1. Fetch accused records
    accused_df = db.execute("SELECT accused_id, name, age, gender, rowdy_sheeter, criminal_history FROM accused").fetchdf()
    if accused_df.empty:
        return []
        
    # 2. Get network metrics (betweenness centrality) for SNA weighting
    network_data = build_network_graph()
    centralities = {}
    for elem in network_data.get("elements", []):
        data = elem.get("data", {})
        if data.get("type") == "accused":
            centralities[data["id"]] = data.get("betweenness_centrality", 0.0)
            
    offenders = []
    for _, row in accused_df.iterrows():
        a_id = row['accused_id']
        name = row['name'] or f"Accused {a_id[-6:]}"
        
        # History count
        try:
            history = json.loads(row['criminal_history']) if row['criminal_history'] else []
        except Exception:
            history = []
        cases_count = len(history)
        
        # Rowdy sheeter
        is_rowdy = bool(row['rowdy_sheeter'])
        
        # Centrality
        cent = centralities.get(a_id, 0.0)
        
        # Jurisdictions / PS count (from incidents)
        ps_count = 1
        if cases_count > 0:
            placeholders = ",".join(["?"] * cases_count)
            ps_rows = db.execute(f"SELECT DISTINCT ps_jurisdiction FROM incidents WHERE fir_no IN ({placeholders})", history).fetchall()
            ps_count = len(ps_rows) if ps_rows else 1
            
        # Compute points based on formula config
        hist_pts = min(45, cases_count * 15)
        rowdy_pts = 25 if is_rowdy else 0
        cent_pts = min(30, int(cent * 100))
        juris_pts = min(20, ps_count * 10)
        
        total_raw = hist_pts + rowdy_pts + cent_pts + juris_pts
        # Normalize to 0-100 scale
        normalized_score = min(100, int((total_raw / 120.0) * 100))
        
        # Build explanation breakdown
        breakdown = [
            {"factor": "Criminal History Frequency", "points": hist_pts, "max": 45, "detail": f"{cases_count} registered cases"},
            {"factor": "Rowdy Sheeter Designation", "points": rowdy_pts, "max": 25, "detail": "Active sheet record" if is_rowdy else "No active record"},
            {"factor": "Criminal Network Centrality", "points": cent_pts, "max": 30, "detail": f"Kingpin score: {cent:.3f}"},
            {"factor": "Multi-Jurisdictional MO Recurrence", "points": juris_pts, "max": 20, "detail": f"Active across {ps_count} PS jurisdictions"}
        ]
        
        offenders.append({
            "accused_id": a_id,
            "name": name,
            "gender": row['gender'],
            "age": int(row['age']) if row['age'] else None,
            "risk_score": normalized_score,
            "breakdown": breakdown,
            "rowdy_sheeter": is_rowdy
        })
        
    # Sort offenders by risk score descending
    offenders.sort(key=lambda x: x["risk_score"], reverse=True)
    return offenders[:limit]
