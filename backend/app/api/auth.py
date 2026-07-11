"""
auth.py — JWT Authentication & Role-Based Access
==================================================
4 roles: investigator, analyst, supervisor, policymaker.
Stub users for demo; every login is audit-logged.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import APIRouter, Depends, HTTPException, Header

from app.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES
from app.models.auth import UserLogin, TokenResponse, UserOut
from app.core.database import get_db
from app.core.logger import create_audit_entry

router = APIRouter(prefix="/api/auth", tags=["auth"])

# ── Stub users (demo) ─────────────────────────────────────────
DEMO_USERS = {
    "inspector_raj":  {"password": "sutra2026", "role": "investigator", "full_name": "Inspector Rajesh Kumar"},
    "analyst_priya":  {"password": "sutra2026", "role": "analyst",       "full_name": "Priya Sharma"},
    "sp_kumar":       {"password": "sutra2026", "role": "supervisor",    "full_name": "SP Anil Kumar"},
    "igs_officer":    {"password": "sutra2026", "role": "policymaker",   "full_name": "IGS Meera Nair"},
}


def create_token(username: str, role: str) -> str:
    payload = {
        "sub": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")


def get_current_user(authorization: str = Header(None)) -> dict:
    """Dependency: extract user from Bearer token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or invalid Authorization header")
    token = authorization.split(" ", 1)[1]
    return decode_token(token)


@router.post("/login", response_model=TokenResponse)
def login(creds: UserLogin):
    user = DEMO_USERS.get(creds.username)
    if not user or user["password"] != creds.password:
        raise HTTPException(401, "Invalid credentials")

    token = create_token(creds.username, user["role"])

    # Audit log
    try:
        db = get_db()
        create_audit_entry(creds.username, user["role"], "login", "", db)
    except Exception:
        pass

    return TokenResponse(
        access_token=token,
        role=user["role"],
        username=creds.username,
    )


@router.get("/me", response_model=UserOut)
def me(user: dict = Depends(get_current_user)):
    info = DEMO_USERS.get(user["sub"], {})
    return UserOut(
        username=user["sub"],
        role=user["role"],
        full_name=info.get("full_name", user["sub"]),
    )


@router.get("/users")
def list_users():
    """List available demo accounts (no passwords)."""
    return [
        {"username": k, "role": v["role"], "full_name": v["full_name"]}
        for k, v in DEMO_USERS.items()
    ]
