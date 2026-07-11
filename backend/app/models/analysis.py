"""
Pydantic models for analysis results and chat.
"""
from pydantic import BaseModel, Field
from typing import Optional, Any


class HexCell(BaseModel):
    h3_index: str
    lat: float
    lon: float
    count: int = 0
    z_score: Optional[float] = None
    p_value: Optional[float] = None
    significance: Optional[str] = None  # hot / cold / not_significant
    cluster_type: Optional[str] = None  # HH / LL / HL / LH (LISA)


class EmergingAlert(BaseModel):
    h3_index: str
    lat: float
    lon: float
    trend_class: str  # new / intensifying / persistent / diminishing / sporadic
    crime_head: str
    district: str
    ps: str
    beat: Optional[int] = None
    pct_change: Optional[float] = None
    alert_text: str  # police-language alert message
    recommended_action: str


class NetworkNode(BaseModel):
    id: str
    label: str
    type: str  # accused / victim / location / account / fir
    centrality_degree: Optional[float] = None
    centrality_betweenness: Optional[float] = None
    centrality_eigenvector: Optional[float] = None
    community: Optional[int] = None


class ChatMessage(BaseModel):
    role: str  # user / assistant / system
    content: str
    tool_used: Optional[str] = None
    evidence: list[str] = []
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    language: str = "en"  # en / kn
