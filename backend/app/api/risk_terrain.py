from fastapi import APIRouter, Query
from app.core.rtm import run_risk_terrain_modeling
from app.core.envelope import wrap

router = APIRouter(prefix="/api/risk_terrain", tags=["risk_terrain"])

@router.get("/surface")
def get_rtm_surface(
    district: str = Query("Bengaluru City"),
    crime_head: str = Query("burglary")
):
    """
    Computes environmental-only Risk Terrain Modeling (RTM) and SHAP feature importances.
    """
    res = run_risk_terrain_modeling(district=district, crime_head=crime_head)
    
    evidence = [
        f"Analyzed risk features based ONLY on POIs (ATMs, liquor outlets, transit stops, vacant land)",
        f"Strictly zero past-crime counts were used as predictors to prevent bias feedback loops",
        f"Top global risk driver: {res['global_feature_importance'][0]['feature'] if res['global_feature_importance'] else 'N/A'}"
    ]
    
    action_text = "Perform environmental audits (improve lighting, deploy CCTV) near high-density liquor and ATM cells."
    
    return wrap(
        result=res,
        method="Risk Terrain Modeling + Logistic Regression",
        evidence=evidence,
        action_text=action_text,
        confidence="advisory: true"
    )

@router.get("/explain")
def explain_hex_risk(
    h3_index: str,
    district: str = Query("Bengaluru City"),
    crime_head: str = Query("burglary")
):
    """
    Returns SHAP-like feature contributions explaining why a specific hex has elevated risk.
    """
    res = run_risk_terrain_modeling(district=district, crime_head=crime_head)
    
    # Find the specific hex
    hex_data = None
    for item in res.get("risk_surface", []):
        if item["h3_index"] == h3_index:
            hex_data = item
            break
            
    if not hex_data:
        return wrap(
            result={"message": f"Hex {h3_index} not found in top risk cells or no data available."},
            method="SHAP explanation"
        )
        
    evidence = [
        f"Hex index: {h3_index}",
        f"Risk probability: {hex_data['risk_score']}",
        f"Primary risk drivers: {', '.join(hex_data['top_drivers'])}"
    ]
    
    return wrap(
        result=hex_data,
        method="SHAP local feature attribution",
        evidence=evidence,
        action_text=f"Check lighting and pedestrian flow in cell {h3_index} to mitigate key risk drivers."
    )
