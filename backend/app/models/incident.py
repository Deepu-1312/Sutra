"""
Pydantic models for incidents and analysis results.
"""
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


class IncidentOut(BaseModel):
    fir_no: str
    crime_head: str
    ipc_sections: Optional[str] = None
    bns_sections: Optional[str] = None
    datetime_occurrence: Optional[str] = None
    district: str
    ps_jurisdiction: str
    beat_no: Optional[int] = None
    lat: float
    lon: float
    mo_tags: Optional[str] = None
    investigation_status: Optional[str] = None
    property_value: Optional[float] = 0


class IncidentFilter(BaseModel):
    district: Optional[str] = None
    ps_jurisdiction: Optional[str] = None
    crime_head: Optional[str] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    limit: int = Field(default=5000, le=50000)


class DataQualityReport(BaseModel):
    total_raw_rows: int = 0
    columns_mapped: dict = {}
    rows_cleaned: int = 0
    rows_geocoded: int = 0
    rows_deduped: int = 0
    rows_flagged: int = 0
    ipc_normalized: int = 0
    rows_inserted: int = 0
    errors: list[str] = []
