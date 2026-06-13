from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.db_models import SearchLog
from backend.models.schemas import SearchRequest, SearchResponse, MatchedItem
from backend.services.matcher import find_candidates
from backend.services.ai_resolver import resolve

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("/", response_model=SearchResponse)
def search(body: SearchRequest, db: Session = Depends(get_db)):
    candidates = find_candidates(body.query, db)
    result     = resolve(body.query, candidates)

    matched = [
        MatchedItem(
            type=c["type"],
            id=c["id"],
            title=c["title"],
            error_code=c.get("error_code"),
            incident_id=c.get("incident_id"),
            category=c["category"],
            fuzzy_score=c["fuzzy_score"],
        )
        for c in candidates
    ]

    # Log the search
    top = candidates[0] if candidates else None
    db.add(SearchLog(
        query=body.query,
        top_match_type=result["primary_source"],
        top_match_id=top["id"] if top else None,
        confidence=result["confidence"],
    ))
    db.commit()

    return SearchResponse(
        query=body.query,
        resolution=result["resolution"],
        confidence=result["confidence"],
        primary_source=result["primary_source"],
        workaround=result["workaround"],
        permanent_fix=result["permanent_fix"],
        matched_items=matched,
        disclaimer="This resolution is generated from KEDB and historical incident data. Always verify before applying in production.",
    )
