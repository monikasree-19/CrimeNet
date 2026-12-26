import random
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional

from app.database.connection import get_db
from app.models.entities import Person, Case

router = APIRouter(prefix="/random", tags=["Random Demo Navigation"])

_last_person_id = None
_last_case_id = None


@router.get("/person", response_model=Dict[str, Any])
def get_random_person(exclude: Optional[str] = Query(None), db: Session = Depends(get_db)):
    global _last_person_id
    all_persons = db.query(Person.id, Person.first_name, Person.last_name, Person.community_id).all()
    if not all_persons:
        return {"id": "P001", "name": "Rajesh Sharma", "community_id": "Community_A"}

    candidates = [p for p in all_persons if p.id != exclude and p.id != _last_person_id]
    if not candidates:
        candidates = [p for p in all_persons if p.id != exclude]
    if not candidates:
        candidates = all_persons

    chosen = random.choice(candidates)
    _last_person_id = chosen.id
    return {
        "id": chosen.id,
        "name": f"{chosen.first_name} {chosen.last_name}",
        "community_id": chosen.community_id
    }


@router.get("/case", response_model=Dict[str, Any])
def get_random_case(exclude: Optional[str] = Query(None), db: Session = Depends(get_db)):
    global _last_case_id
    all_cases = db.query(Case.id, Case.title, Case.status).all()
    if not all_cases:
        return {"id": "CASE-2026-001", "title": "Operation Harbor Echo"}

    candidates = [c for c in all_cases if c.id != exclude and c.id != _last_case_id]
    if not candidates:
        candidates = [c for c in all_cases if c.id != exclude]
    if not candidates:
        candidates = all_cases

    chosen = random.choice(candidates)
    _last_case_id = chosen.id
    return {
        "id": chosen.id,
        "title": chosen.title,
        "status": chosen.status
    }


@router.get("/community", response_model=Dict[str, Any])
def get_random_community(exclude: Optional[str] = Query(None)):
    comms = ["Community_A", "Community_B", "Community_C", "Community_D"]
    candidates = [c for c in comms if c != exclude]
    chosen = random.choice(candidates if candidates else comms)
    return {
        "community_id": chosen,
        "label": chosen.replace("_", " ")
    }
