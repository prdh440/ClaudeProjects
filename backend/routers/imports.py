"""Bulk import from JSON files (KEDB or incident history)."""
import json
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.db_models import KnownError, Incident

router = APIRouter(prefix="/api/import", tags=["import"])


@router.post("/kedb")
async def import_kedb(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(400, "Invalid JSON file")

    if not isinstance(data, list):
        raise HTTPException(400, "JSON must be an array of KEDB entries")

    imported, skipped = 0, 0
    for item in data:
        if db.query(KnownError).filter_by(error_code=item.get("error_code", "")).first():
            skipped += 1
            continue
        entry = KnownError(
            error_code=item["error_code"],
            title=item["title"],
            symptoms=item["symptoms"],
            root_cause=item["root_cause"],
            workaround=item["workaround"],
            permanent_fix=item["permanent_fix"],
            category=item.get("category", "General"),
            severity=item.get("severity", "Medium"),
            tags=", ".join(item["tags"]) if isinstance(item.get("tags"), list) else item.get("tags", ""),
        )
        db.add(entry)
        imported += 1

    db.commit()
    return {"imported": imported, "skipped": skipped}


@router.post("/incidents")
async def import_incidents(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(400, "Invalid JSON file")

    if not isinstance(data, list):
        raise HTTPException(400, "JSON must be an array of incident records")

    imported, skipped = 0, 0
    for item in data:
        if db.query(Incident).filter_by(incident_id=item.get("incident_id", "")).first():
            skipped += 1
            continue
        inc = Incident(
            incident_id=item["incident_id"],
            title=item["title"],
            description=item["description"],
            symptoms=item["symptoms"],
            category=item.get("category", "General"),
            resolution=item["resolution"],
            root_cause=item["root_cause"],
            resolution_time_mins=item.get("resolution_time_mins"),
            resolved_by=item.get("resolved_by"),
        )
        db.add(inc)
        imported += 1

    db.commit()
    return {"imported": imported, "skipped": skipped}


@router.post("/seed")
def seed_from_sample_data(db: Session = Depends(get_db)):
    """Load the bundled sample KEDB and incident data into the database."""
    import os, pathlib
    base = pathlib.Path(__file__).parent.parent.parent / "data"

    results = {}
    for filename, model, label in [
        ("sample_kedb.json", "kedb", "kedb"),
        ("sample_incidents.json", "incident", "incidents"),
    ]:
        path = base / filename
        if not path.exists():
            results[label] = "file not found"
            continue
        with open(path) as f:
            data = json.load(f)

        imported = skipped = 0
        for item in data:
            if label == "kedb":
                if db.query(KnownError).filter_by(error_code=item["error_code"]).first():
                    skipped += 1
                    continue
                entry = KnownError(
                    error_code=item["error_code"],
                    title=item["title"],
                    symptoms=item["symptoms"],
                    root_cause=item["root_cause"],
                    workaround=item["workaround"],
                    permanent_fix=item["permanent_fix"],
                    category=item.get("category", "General"),
                    severity=item.get("severity", "Medium"),
                    tags=", ".join(item["tags"]) if isinstance(item.get("tags"), list) else item.get("tags", ""),
                )
                db.add(entry)
            else:
                if db.query(Incident).filter_by(incident_id=item["incident_id"]).first():
                    skipped += 1
                    continue
                inc = Incident(
                    incident_id=item["incident_id"],
                    title=item["title"],
                    description=item["description"],
                    symptoms=item["symptoms"],
                    category=item.get("category", "General"),
                    resolution=item["resolution"],
                    root_cause=item["root_cause"],
                    resolution_time_mins=item.get("resolution_time_mins"),
                    resolved_by=item.get("resolved_by"),
                )
                db.add(inc)
            imported += 1

        db.commit()
        results[label] = {"imported": imported, "skipped": skipped}

    return results
