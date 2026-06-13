from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.db_models import KnownError
from backend.models.schemas import KnownErrorCreate, KnownErrorOut

router = APIRouter(prefix="/api/kedb", tags=["kedb"])


@router.get("/", response_model=list[KnownErrorOut])
def list_entries(category: str | None = None, db: Session = Depends(get_db)):
    q = db.query(KnownError)
    if category:
        q = q.filter(KnownError.category == category)
    return q.order_by(KnownError.error_code).all()


@router.get("/{entry_id}", response_model=KnownErrorOut)
def get_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(KnownError).get(entry_id)
    if not entry:
        raise HTTPException(404, "KEDB entry not found")
    return entry


@router.post("/", response_model=KnownErrorOut, status_code=201)
def create_entry(body: KnownErrorCreate, db: Session = Depends(get_db)):
    if db.query(KnownError).filter_by(error_code=body.error_code).first():
        raise HTTPException(409, f"Error code {body.error_code} already exists")
    entry = KnownError(**body.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{entry_id}", response_model=KnownErrorOut)
def update_entry(entry_id: int, body: KnownErrorCreate, db: Session = Depends(get_db)):
    entry = db.query(KnownError).get(entry_id)
    if not entry:
        raise HTTPException(404, "KEDB entry not found")
    for k, v in body.model_dump().items():
        setattr(entry, k, v)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=204)
def delete_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(KnownError).get(entry_id)
    if not entry:
        raise HTTPException(404, "KEDB entry not found")
    db.delete(entry)
    db.commit()


@router.get("/categories/list")
def list_categories(db: Session = Depends(get_db)):
    rows = db.query(KnownError.category).distinct().all()
    return sorted(set(r[0] for r in rows))
