"""
API stubs for analytical modules (Phase 2+).
Each will be fully implemented in its respective phase.
"""
from fastapi import APIRouter
from app.core.envelope import wrap

# ── Spatial (Phase 2) ─────────────────────────────────────────
spatial_router = APIRouter(prefix="/api/spatial", tags=["spatial"])

@spatial_router.get("/hotspots")
def get_hotspots(district: str = None, crime_head: str = None):
    return wrap(result={"message": "Phase 2: Gi*/LISA hotspot analysis"}, method="Getis-Ord Gi* (esda)")

@spatial_router.get("/lisa")
def get_lisa(district: str = None):
    return wrap(result={"message": "Phase 2: Local Moran's I (LISA) cluster map"}, method="Local Moran's I (esda)")

# ── Emerging (Phase 2) ────────────────────────────────────────
emerging_router = APIRouter(prefix="/api/emerging", tags=["emerging"])

@emerging_router.get("/alerts")
def get_alerts():
    return wrap(result={"message": "Phase 2: Emerging hotspot alerts"}, method="Mann-Kendall trend test")

# ── Forecasting (Phase 4) ─────────────────────────────────────
forecasting_router = APIRouter(prefix="/api/forecasting", tags=["forecasting"])

@forecasting_router.get("/knox")
def knox_test():
    return wrap(result={"message": "Phase 4: Knox space-time interaction test"}, method="Knox test (Monte Carlo)")

@forecasting_router.get("/predict")
def predict():
    return wrap(result={"message": "Phase 4: 7-day Hawkes/ETAS forecast"}, method="Custom Hawkes/ETAS")

# ── Risk Terrain (Phase 4) ────────────────────────────────────
risk_terrain_router = APIRouter(prefix="/api/risk_terrain", tags=["risk_terrain"])

@risk_terrain_router.get("/surface")
def rtm_surface():
    return wrap(result={"message": "Phase 4: RTM env-only risk surface"}, method="Risk Terrain Modeling + SHAP")

@risk_terrain_router.get("/explain")
def explain_risk(h3_index: str = None):
    return wrap(result={"message": "Phase 4: SHAP explanation for hex"}, method="SHAP feature attribution")

# ── Network (Phase 3) ─────────────────────────────────────────
network_router = APIRouter(prefix="/api/network", tags=["network"])

@network_router.get("/graph")
def get_graph(entity: str = None):
    return wrap(result={"message": "Phase 3: Criminal network graph"}, method="NetworkX + centrality measures")

@network_router.get("/communities")
def detect_communities():
    return wrap(result={"message": "Phase 3: Louvain community detection"}, method="Louvain (python-louvain)")

# ── Deployment (Phase 4.5) ────────────────────────────────────
deployment_router = APIRouter(prefix="/api/deployment", tags=["deployment"])

@deployment_router.get("/plan")
def get_plan():
    return wrap(result={"message": "Phase 4.5: Beat-wise patrol allocation"}, method="Deployment Advisor")

# ── Validation (Phase 4) ──────────────────────────────────────
validation_router = APIRouter(prefix="/api/validation", tags=["validation"])

@validation_router.get("/metrics")
def get_metrics():
    return wrap(result={"message": "Phase 4: PAI + hit-rate on temporal holdout"}, method="PAI validation")

# ── Chat (Phase 5) ────────────────────────────────────────────
chat_router = APIRouter(prefix="/api/chat", tags=["chat"])

@chat_router.post("/ask")
def ask(message: str = ""):
    return wrap(result={"message": "Phase 5: Ask SUTRA conversational AI"}, method="Gemini function-calling + fallback")
