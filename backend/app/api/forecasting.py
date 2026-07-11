from fastapi import APIRouter, Query
from typing import Optional
from app.core.forecasting import run_knox_test, generate_hawkes_forecast
from app.core.envelope import wrap

router = APIRouter(prefix="/api/forecasting", tags=["forecasting"])

@router.get("/knox")
def get_knox_test(
    crime_head: str = Query("burglary"),
    s_dist: float = Query(400.0),
    t_diff: float = Query(7.0)
):
    """
    Runs the Knox space-time interaction test to identify near-repeat victimization.
    """
    res = run_knox_test(crime_head=crime_head, s_dist_m=s_dist, t_diff_days=t_diff)
    
    evidence = [
        f"Analyzed space-time interaction for crime: '{crime_head}'",
        f"Spatial threshold: {s_dist}m, Temporal threshold: {t_diff} days",
        f"Observed close pairs: {res['observed_close_pairs']}",
        f"Expected close pairs (mean): {res['expected_mean']}"
    ]
    
    action_text = "Deploy targeted patrols around recent incident locations within 400m for the next 7 days." if res["p_value"] < 0.05 else "Normal routine patrols. No significant near-repeat clustering detected."
    
    return wrap(
        result=res,
        method="Knox Interaction Test (Monte Carlo)",
        evidence=evidence,
        action_text=action_text,
        confidence=f"p = {res['p_value']}"
    )

@router.get("/predict")
def get_hawkes_forecast(
    crime_head: str = Query("burglary")
):
    """
    Computes a 7-day Hawkes/ETAS forward risk forecast per H3 hex.
    """
    res = generate_hawkes_forecast(crime_head=crime_head)
    
    evidence = [
        f"Calculated baseline rates and self-excitation for {len(res)} active cells",
        f"Hawkes params: alpha=0.4 (amplitude), beta=0.1 (decay rate)"
    ]
    
    top_cell = res[0]["h3_index"] if res else "N/A"
    action_text = f"Prioritize high-risk patrol coverage in cell {top_cell} based on recent localized spikes."
    
    return wrap(
        result=res,
        method="Hawkes Self-Exciting Point Process",
        evidence=evidence,
        action_text=action_text,
        confidence="advisory: true"
    )
