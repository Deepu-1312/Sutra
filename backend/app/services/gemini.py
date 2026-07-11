"""
gemini.py — Gemini API Tool-Calling Agent (stub for Phase 5)
=============================================================
Will be fully implemented in Phase 5 (Ask SUTRA).
Provides the tool registry and deterministic fallback.
"""
from __future__ import annotations

# Tool registry for Ask SUTRA (Phase 5)
TOOL_REGISTRY = {
    "get_hotspots": {"endpoint": "/api/spatial/hotspots", "description": "Get Gi*/LISA hotspot analysis"},
    "get_emerging_alerts": {"endpoint": "/api/emerging/alerts", "description": "Get emerging hotspot alerts"},
    "get_network": {"endpoint": "/api/network/graph", "description": "Get criminal network graph"},
    "detect_groups": {"endpoint": "/api/network/communities", "description": "Detect organized groups via Louvain"},
    "get_forecast": {"endpoint": "/api/forecasting/predict", "description": "Get 7-day Hawkes forecast surface"},
    "explain_risk": {"endpoint": "/api/risk_terrain/explain", "description": "Get RTM+SHAP explanation for an area"},
    "get_deployment_plan": {"endpoint": "/api/deployment/plan", "description": "Get beat-wise patrol allocation"},
    "rank_offenders": {"endpoint": "/api/offender/rank", "description": "Get ranked offender risk scores"},
    "similar_cases": {"endpoint": "/api/decision/similar", "description": "Find similar past cases"},
}


def deterministic_fallback(query: str) -> dict | None:
    """
    Keyword-based fallback if Gemini misroutes or is unavailable.
    Returns {"tool": str, "params": dict} or None.
    """
    q = query.lower()
    if any(w in q for w in ["hotspot", "hot spot", "ಹಾಟ್‌ಸ್ಪಾಟ್"]):
        return {"tool": "get_hotspots", "params": {}}
    if any(w in q for w in ["emerging", "alert", "intensif", "trend"]):
        return {"tool": "get_emerging_alerts", "params": {}}
    if any(w in q for w in ["network", "connect", "linked", "ring", "gang", "ಸಂಪರ್ಕ"]):
        return {"tool": "get_network", "params": {}}
    if any(w in q for w in ["community", "group", "organized", "louvain"]):
        return {"tool": "detect_groups", "params": {}}
    if any(w in q for w in ["forecast", "predict", "next week", "7 day"]):
        return {"tool": "get_forecast", "params": {}}
    if any(w in q for w in ["why", "risk", "terrain", "shap", "explain", "ಏಕೆ"]):
        return {"tool": "explain_risk", "params": {}}
    if any(w in q for w in ["deploy", "patrol", "beat", "allocation"]):
        return {"tool": "get_deployment_plan", "params": {}}
    if any(w in q for w in ["offender", "priorit", "rank", "suspect"]):
        return {"tool": "rank_offenders", "params": {}}
    if any(w in q for w in ["similar", "case", "past"]):
        return {"tool": "similar_cases", "params": {}}
    return None
