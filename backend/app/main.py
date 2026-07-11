"""
main.py — SUTRA FastAPI Application Entrypoint
================================================
State Unified Threat & Relationship Analytics

One-command startup: uvicorn app.main:app --reload
"""
from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS, HOST, PORT
from app.core.database import init_db, get_db, table_count
from app.core.generator import seed_database
from app.core.logger import create_audit_entry, verify_chain
from app.api import auth, incidents, spatial, emerging, network, forecasting, risk_terrain, deployment, validation, chat, sociology, decision_support



@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB, seed if empty."""
    init_db()
    db = get_db()
    if table_count("incidents") == 0:
        print("[SUTRA] Seeding synthetic data (~60k incidents)...")
        counts = seed_database(db)
        print(f"[SUTRA] Seeded: {counts}")
        create_audit_entry("system", "system", "seed_database", str(counts), db)
    else:
        print(f"[SUTRA] {table_count('incidents')} incidents already loaded.")
    yield


app = FastAPI(
    title="SUTRA — State Unified Threat & Relationship Analytics",
    description="AI-Driven Crime Intelligence & Analytics Platform for KSP",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(incidents.router)
app.include_router(spatial.router)
app.include_router(emerging.router)
app.include_router(forecasting.router)
app.include_router(risk_terrain.router)
app.include_router(network.router)
app.include_router(deployment.router)
app.include_router(validation.router)
app.include_router(chat.router)
app.include_router(sociology.router)
app.include_router(decision_support.router)



@app.get("/")
def root():
    return {
        "name": "SUTRA",
        "version": "1.0.0",
        "tagline": "State Unified Threat & Relationship Analytics",
        "status": "operational",
    }


@app.get("/api/health")
def health():
    db = get_db()
    return {
        "status": "healthy",
        "incidents": table_count("incidents"),
        "accused": table_count("accused"),
        "pois": table_count("pois"),
        "audit_chain": verify_chain(db),
    }


@app.get("/api/audit")
def get_audit_log(limit: int = 50):
    """Return recent audit log entries + chain integrity status."""
    db = get_db()
    rows = db.execute(
        "SELECT * FROM audit_log ORDER BY log_id DESC LIMIT ?", [limit]
    ).fetchdf().to_dict(orient="records")
    return {
        "entries": rows,
        "chain_integrity": verify_chain(db),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
