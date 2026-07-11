"""
SUTRA Configuration — environment variables and app settings.
"""
import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent          # backend/
DATA_DIR = BASE_DIR / "data"
DEMO_ASSETS_DIR = BASE_DIR / "demo_assets"

# ── Database ───────────────────────────────────────────────────
DUCKDB_PATH = str(DATA_DIR / "sutra.duckdb")

# ── Auth ───────────────────────────────────────────────────────
JWT_SECRET = os.getenv("SUTRA_JWT_SECRET", "sutra-dev-secret-change-in-prod")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("SUTRA_JWT_EXPIRE_MIN", "480"))   # 8 hrs

# ── Gemini ─────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ── Generator ──────────────────────────────────────────────────
SEED = 42                        # demo-deterministic everywhere
TOTAL_INCIDENTS = 60_000

# ── Server ─────────────────────────────────────────────────────
HOST = os.getenv("SUTRA_HOST", "0.0.0.0")
PORT = int(os.getenv("SUTRA_PORT", "8000"))
CORS_ORIGINS = os.getenv("SUTRA_CORS", "http://localhost:5173").split(",")
