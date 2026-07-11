"""
logger.py — Hash-Chained (Tamper-Evident) Audit Logger
=======================================================
Every query and action in SUTRA is logged with a hash chain:
each row hashes the previous row's hash → tamper-evident audit trail.

This satisfies the governance requirement: who queried what, when,
with a cryptographic chain that detects retroactive edits.
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from typing import Optional


# In-memory chain head (reset on restart — DuckDB picks up the last stored hash on init)
_last_hash: str = "GENESIS"


def _compute_hash(ts: str, user_id: str, role: str, action: str, detail: str, prev_hash: str) -> str:
    """SHA-256 of the concatenated row fields + previous hash → chain link."""
    payload = f"{ts}|{user_id}|{role}|{action}|{detail}|{prev_hash}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def create_audit_entry(
    user_id: str,
    role: str,
    action: str,
    detail: str = "",
    db=None,
) -> dict:
    """
    Create a hash-chained audit log entry.

    Args:
        user_id: JWT subject (username or 'system')
        role: one of investigator / analyst / supervisor / policymaker / system
        action: short verb phrase (e.g. 'query_hotspots', 'ingest_excel', 'login')
        detail: JSON string or free text of query params / context
        db: DuckDB connection (if provided, inserts immediately)

    Returns:
        The audit dict ready for insertion.
    """
    global _last_hash

    ts = datetime.now(timezone.utc).isoformat()
    row_hash = _compute_hash(ts, user_id, role, action, detail, _last_hash)

    entry = {
        "ts": ts,
        "user_id": user_id,
        "role": role,
        "action": action,
        "detail": detail,
        "prev_hash": _last_hash,
        "row_hash": row_hash,
    }

    if db is not None:
        db.execute(
            """
            INSERT INTO audit_log (ts, user_id, role, action, detail, prev_hash, row_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [ts, user_id, role, action, detail, _last_hash, row_hash],
        )

    _last_hash = row_hash
    return entry


def init_chain_from_db(db) -> None:
    """Load the last hash from the audit_log table to resume the chain after restart."""
    global _last_hash
    result = db.execute(
        "SELECT row_hash FROM audit_log ORDER BY log_id DESC LIMIT 1"
    ).fetchone()
    if result:
        _last_hash = result[0]


def verify_chain(db) -> dict:
    """
    Verify the full audit chain integrity.

    Returns:
        {"valid": bool, "total_rows": int, "broken_at": int | None}
    """
    rows = db.execute(
        "SELECT log_id, ts, user_id, role, action, detail, prev_hash, row_hash "
        "FROM audit_log ORDER BY log_id ASC"
    ).fetchall()

    if not rows:
        return {"valid": True, "total_rows": 0, "broken_at": None}

    prev = "GENESIS"
    for row in rows:
        log_id, ts, user_id, role, action, detail, stored_prev, stored_hash = row
        if stored_prev != prev:
            return {"valid": False, "total_rows": len(rows), "broken_at": log_id}
        expected = _compute_hash(ts, user_id, role, action, detail, prev)
        if expected != stored_hash:
            return {"valid": False, "total_rows": len(rows), "broken_at": log_id}
        prev = stored_hash

    return {"valid": True, "total_rows": len(rows), "broken_at": None}
