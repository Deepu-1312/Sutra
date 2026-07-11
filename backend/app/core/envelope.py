"""
envelope.py — Standard Response Envelope
=========================================
Every analytical endpoint in SUTRA returns this envelope.
It ensures the insight→action loop is structural, not bolted on.

Schema:
{
  "result":  { ...module-specific payload... },
  "evidence": ["FIR-2026-BLR-04412", ...],
  "recommended_action": {
      "text": "Reinforce Beat 7, Jayanagar PS, 19:00–23:00...",
      "target": {"district": "...", "station": "...", "beat": 7},
      "basis": "Top-decile Hawkes forecast cells intersect Beat 7; PAI-validated."
  },
  "meta": {"method": "Getis-Ord Gi* (esda)", "confidence": "z=3.1, p<0.01", "advisory": true}
}
"""
from __future__ import annotations
from typing import Any, Optional
from pydantic import BaseModel, Field


class ActionTarget(BaseModel):
    """Beat-level target for a recommended action."""
    district: Optional[str] = None
    station: Optional[str] = None
    beat: Optional[int] = None


class RecommendedAction(BaseModel):
    """Police-language recommended action attached to every analytical result."""
    text: str = Field(..., description="Plain-language police action")
    target: Optional[ActionTarget] = None
    basis: str = Field("", description="Evidence basis for this recommendation")


class Meta(BaseModel):
    """Methodology + confidence metadata."""
    method: str = Field(..., description="Named analytical method")
    confidence: Optional[str] = None
    advisory: bool = Field(True, description="Always True — SUTRA is advisory")


class SutraEnvelope(BaseModel):
    """
    The standard response envelope for every SUTRA analytical endpoint.
    Ensures insight→action + evidence trail are structural.
    """
    result: Any = Field(..., description="Module-specific payload (hexes, graph, scores, etc.)")
    evidence: list[str] = Field(default_factory=list, description="FIR numbers, features, data sources")
    recommended_action: Optional[RecommendedAction] = None
    meta: Meta


def wrap(
    result: Any,
    *,
    method: str,
    evidence: list[str] | None = None,
    action_text: str | None = None,
    action_target: dict | None = None,
    action_basis: str = "",
    confidence: str | None = None,
) -> dict:
    """
    Convenience helper to build a SutraEnvelope dict from any module.

    Usage:
        return wrap(
            result={"hexes": [...], "stats": {...}},
            method="Getis-Ord Gi* (esda)",
            evidence=["FIR-2026-BLR-04412"],
            action_text="Reinforce Beat 7...",
            action_target={"district": "Bengaluru City", "station": "Jayanagar PS", "beat": 7},
            action_basis="Top-decile forecast cells intersect Beat 7.",
            confidence="z=3.1, p<0.01",
        )
    """
    action = None
    if action_text:
        target = ActionTarget(**action_target) if action_target else None
        action = RecommendedAction(text=action_text, target=target, basis=action_basis)

    env = SutraEnvelope(
        result=result,
        evidence=evidence or [],
        recommended_action=action,
        meta=Meta(method=method, confidence=confidence),
    )
    return env.model_dump()
