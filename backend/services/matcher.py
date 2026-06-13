"""
Fuzzy + keyword matching to find candidate KEDB / incident records
for a given problem statement.
"""
from __future__ import annotations
from rapidfuzz import fuzz
from sqlalchemy.orm import Session
from backend.models.db_models import KnownError, Incident
from backend.config import settings


def _searchable_text(obj) -> str:
    """Concatenate all searchable fields of a record into one string."""
    if isinstance(obj, KnownError):
        return " ".join([
            obj.title, obj.symptoms, obj.root_cause,
            obj.workaround, obj.permanent_fix, obj.tags,
        ])
    if isinstance(obj, Incident):
        return " ".join([
            obj.title, obj.description, obj.symptoms,
            obj.resolution, obj.root_cause,
        ])
    return ""


def _score(query: str, text: str) -> float:
    """
    Combined fuzzy score:
    - token_set_ratio handles word-order variations
    - partial_ratio catches substring matches
    Returns 0–100.
    """
    q = query.lower()
    t = text.lower()
    token  = fuzz.token_set_ratio(q, t)
    partial = fuzz.partial_ratio(q, t)
    return round((token * 0.65 + partial * 0.35), 2)


def find_candidates(query: str, db: Session) -> list[dict]:
    """
    Returns top-N scored candidates from both KEDB and incident history.
    Each dict has: type, id, title, score, record (ORM object).
    """
    candidates = []

    for ke in db.query(KnownError).all():
        text  = _searchable_text(ke)
        score = _score(query, text)
        candidates.append({
            "type":       "kedb",
            "id":         ke.id,
            "title":      ke.title,
            "error_code": ke.error_code,
            "incident_id": None,
            "category":   ke.category,
            "fuzzy_score": score,
            "record":     ke,
        })

    for inc in db.query(Incident).all():
        text  = _searchable_text(inc)
        score = _score(query, text)
        candidates.append({
            "type":        "incident",
            "id":          inc.id,
            "title":       inc.title,
            "error_code":  None,
            "incident_id": inc.incident_id,
            "category":    inc.category,
            "fuzzy_score": score,
            "record":      inc,
        })

    candidates.sort(key=lambda c: c["fuzzy_score"], reverse=True)
    return candidates[:settings.max_candidates]
