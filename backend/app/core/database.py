"""
database.py — DuckDB Repository Interface
===========================================
Abstracts the data layer behind a repository interface so it maps
cleanly to PostgreSQL + PostGIS for production (per the pitch).

All analytical modules import `get_db()` to obtain a connection.
Schema creation happens once on startup via `init_db()`.
"""
from __future__ import annotations
import duckdb
from pathlib import Path
from app.config import DUCKDB_PATH, DATA_DIR
from app.core.schema import ALL_DDL
from app.core.logger import init_chain_from_db

import threading

_conn_lock = threading.Lock()
_main_conn: duckdb.DuckDBPyConnection | None = None

def _get_main_connection() -> duckdb.DuckDBPyConnection:
    global _main_conn
    with _conn_lock:
        if _main_conn is None:
            _main_conn = _init_connection()
        return _main_conn

def get_db():
    """Return a thread-safe DuckDB cursor from the main connection."""
    conn = _get_main_connection()
    with _conn_lock:
        return conn.cursor()


def _init_connection() -> duckdb.DuckDBPyConnection:
    """Create the DuckDB file and install spatial extension."""
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(DUCKDB_PATH)
    # Try to install and load spatial extension (non-fatal if unavailable)
    try:
        conn.execute("INSTALL spatial; LOAD spatial;")
    except Exception:
        pass  # spatial extension optional for basic operations
    return conn


def init_db() -> None:
    """
    Create all tables if they don't exist.
    Called once on app startup.
    """
    db = get_db()
    for ddl in ALL_DDL:
        db.execute(ddl)
    # Resume the audit hash chain from existing data
    try:
        init_chain_from_db(db)
    except Exception:
        pass  # first run — no rows yet


def reset_db() -> None:
    """Drop and recreate all tables. USE WITH CAUTION — dev/test only."""
    db = get_db()
    for table in ["audit_log", "pois", "transactions", "financial_accounts",
                   "victims", "accused", "incidents"]:
        db.execute(f"DROP TABLE IF EXISTS {table}")
    init_db()


def table_count(table: str) -> int:
    """Quick row count for a table."""
    db = get_db()
    return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def query_df(sql: str, params: list | None = None):
    """Execute a query and return a Pandas DataFrame."""
    db = get_db()
    if params:
        return db.execute(sql, params).fetchdf()
    return db.execute(sql).fetchdf()
