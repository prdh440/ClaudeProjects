from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ── Known Error ───────────────────────────────────────────────────────────────

class KnownErrorCreate(BaseModel):
    error_code: str
    title: str
    symptoms: str
    root_cause: str
    workaround: str
    permanent_fix: str
    category: str = "General"
    severity: str = "Medium"
    tags: str = ""


class KnownErrorOut(KnownErrorCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Incident ──────────────────────────────────────────────────────────────────

class IncidentCreate(BaseModel):
    incident_id: str
    title: str
    description: str
    symptoms: str
    category: str = "General"
    resolution: str
    root_cause: str
    resolution_time_mins: Optional[int] = None
    resolved_by: Optional[str] = None


class IncidentOut(IncidentCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Search ────────────────────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: str = Field(min_length=5)


class MatchedItem(BaseModel):
    type: str                   # "kedb" | "incident"
    id: int
    title: str
    error_code: Optional[str]   # KEDB only
    incident_id: Optional[str]  # incident only
    category: str
    fuzzy_score: float


class SearchResponse(BaseModel):
    query: str
    resolution: str             # AI-generated resolution
    confidence: float           # 0.0 – 1.0
    primary_source: str         # "kedb" | "incident" | "none"
    workaround: Optional[str]   # immediate action
    permanent_fix: Optional[str]
    matched_items: list[MatchedItem]
    disclaimer: str
