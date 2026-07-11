"""
Pydantic models for authentication.
"""
from pydantic import BaseModel, Field
from typing import Optional


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    username: str
    role: str  # investigator | analyst | supervisor | policymaker
    full_name: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str
