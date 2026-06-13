from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.db_models import Incident
from backend.models.schemas import IncidentCreate, IncidentOut

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("/", response_model=list[IncidentOut])
def list_incidents(category: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Incident)
    if category:
        q = q.filter(Incident.category == category)
    return q.order_by(Incident.created_at.desc()).all()


@router.get("/{incident_db_id}", response_model=IncidentOut)
def get_incident(incident_db_id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).get(incident_db_id)
    if not inc:
        raise HTTPException(404, "Incident not found")
    return inc


@router.post("/", response_model=IncidentOut, status_code=201)
def create_incident(body: IncidentCreate, db: Session = Depends(get_db)):
    if db.query(Incident).filter_by(incident_id=body.incident_id).first():
        raise HTTPException(409, f"Incident {body.incident_id} already exists")
    inc = Incident(**body.model_dump())
    db.add(inc)
    db.commit()
    db.refresh(inc)
    return inc


@router.delete("/{incident_db_id}", status_code=204)
def delete_incident(incident_db_id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).get(incident_db_id)
    if not inc:
        raise HTTPException(404, "Incident not found")
    db.delete(inc)
    db.commit()
