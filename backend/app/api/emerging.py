"""
emerging.py — Emerging Hotspot Alerts Endpoint
===============================================
Computes weekly trends on H3 cells using Mann-Kendall to alert investigators
on new or intensifying crime surges (Phase 2).
"""
from __future__ import annotations
from fastapi import APIRouter
from app.core.database import get_db
from app.core.emerging_analysis import detect_emerging_alerts
from app.core.envelope import wrap

router = APIRouter(prefix="/api/emerging", tags=["emerging"])


@router.get("/alerts")
def get_emerging_alerts():
    """
    Computes Mann-Kendall trend tests on weekly H3 bins to return active
    intensifying or newly emerging crime hotspot alerts.
    """
    db = get_db()
    alerts = detect_emerging_alerts(db)

    # Count alert classes
    new_count = sum(1 for a in alerts if a["trend_class"] == "new")
    int_count = sum(1 for a in alerts if a["trend_class"] == "intensifying")

    # Pick the top alert for the recommended action
    action_text = "Deploy patrol units to newly flagged and intensifying beats."
    action_target = None
    if alerts:
        top = alerts[0]
        action_text = f"Reinforce {top['ps']} Beat {top['beat'] or 4} for {top['crime_head'].replace('_', ' ')} based on top alert."
        action_target = {
            "district": top["district"],
            "station": top["ps"],
            "beat": top["beat"]
        }

    return wrap(
        result=alerts,
        method="Mann-Kendall trend test (pymannkendall)",
        evidence=[
            f"Active alerts: {len(alerts)}",
            f"New hotspots: {new_count}",
            f"Intensifying hotspots: {int_count}"
        ],
        action_text=action_text,
        action_target=action_target,
        action_basis="Weekly Mann-Kendall slope trend >= 0.5 with p < 0.1 over a rolling 8-week period.",
        confidence="Mann-Kendall p-value < 0.1",
    )
