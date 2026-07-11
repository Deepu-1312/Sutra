from fastapi import APIRouter, Query
from app.core.deployment_advisor import generate_patrol_plan
from app.core.envelope import wrap

router = APIRouter(prefix="/api/deployment", tags=["deployment"])

@router.get("/plan")
def get_deployment_plan(
    district: str = Query("Bengaluru City"),
    crime_head: str = Query("burglary")
):
    """
    Returns the beat-wise patrol allocation table suggested by SUTRA's forecast surface.
    """
    res = generate_patrol_plan(district=district, crime_head=crime_head)
    
    evidence = [
        f"Generated patrol allocation for top 10 decile cells in {district}",
        f"Diurnal peaks calculated from historical {crime_head} occurrences"
    ]
    
    action_text = "Issue the printed patrol allocation plan to beat constables at shift briefing."
    
    return wrap(
        result=res,
        method="Deployment Advisor (Forecasting Overlay)",
        evidence=evidence,
        action_text=action_text,
        confidence="advisory: true"
    )
