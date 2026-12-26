from datetime import datetime, timezone
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from app.database.connection import get_db
from app.database.neo4j_client import get_graph_client
from app.models.entities import Case, Person, Vehicle, Location, Organization
from app.models.activities import CaseEntityAssociation, GeneralEvent, LocationEvent, CallRecord
from app.models.intelligence import Alert, AuditLog
from app.models.user import User, UserRole
from app.auth.security import get_current_user, require_role

router = APIRouter(prefix="/cases", tags=["Case Management"])


class CaseCreateRequest(BaseModel):
    id: Optional[str] = None
    title: str
    description: Optional[str] = None
    priority: str = "HIGH"
    lead_investigator: Optional[str] = "Chief Investigator Rajesh Verma"
    status: str = "OPEN"


class CaseUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    lead_investigator: Optional[str] = None


class CaseAssociateRequest(BaseModel):
    entity_type: str  # Person, Vehicle, Location, Event, Document, Alert, Relationship
    entity_id: str
    role: str = "Subject of Interest"


@router.get("", response_model=List[Dict[str, Any]])
@router.get("/", response_model=List[Dict[str, Any]])
def list_cases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cases = db.query(Case).order_by(Case.id.asc()).all()
    results = []
    for c in cases:
        entity_count = db.query(CaseEntityAssociation).filter(CaseEntityAssociation.case_id == c.id).count()
        alerts_count = db.query(Alert).filter(Alert.case_id == c.id).count()
        results.append({
            "id": c.id,
            "title": c.title,
            "status": c.status,
            "priority": c.priority,
            "lead_investigator": c.lead_investigator,
            "created_date": c.created_date.strftime("%d %b %Y") if c.created_date else "01 Feb 2026",
            "entities_count": entity_count,
            "alerts_count": alerts_count
        })
    return results


@router.get("/{case_id}", response_model=Dict[str, Any])
def get_case(
    case_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    case_obj = db.query(Case).filter(Case.id == case_id).first()
    if not case_obj:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    # Associated entities
    associations = db.query(CaseEntityAssociation).filter(CaseEntityAssociation.case_id == case_id).all()
    entities_list = []
    for a in associations:
        name = a.entity_id
        if a.entity_type == "Person":
            p = db.query(Person).filter(Person.id == a.entity_id).first()
            if p:
                name = p.full_name
        elif a.entity_type == "Vehicle":
            v = db.query(Vehicle).filter(Vehicle.id == a.entity_id).first()
            if v:
                name = f"{v.make} {v.model} ({v.license_plate})"
        elif a.entity_type == "Location":
            l = db.query(Location).filter(Location.id == a.entity_id).first()
            if l:
                name = l.name

        entities_list.append({
            "id": a.entity_id,
            "type": a.entity_type,
            "name": name,
            "role": a.role
        })

    # Case alerts
    alerts = db.query(Alert).filter(Alert.case_id == case_id).all()
    alerts_data = [
        {
            "id": alt.id,
            "entity_id": alt.entity_id,
            "alert_type": alt.alert_type,
            "severity": alt.severity,
            "confidence": alt.confidence,
            "status": alt.status,
            "explanation": alt.explanation
        }
        for alt in alerts
    ]

    # Timeline events for this case
    gen_events = db.query(GeneralEvent).filter(GeneralEvent.case_id == case_id).all()
    timeline = []
    for g in gen_events:
        loc = db.query(Location).filter(Location.id == g.location_id).first() if g.location_id else None
        timeline.append({
            "id": g.id,
            "timestamp": g.timestamp.isoformat(),
            "formatted_date": g.timestamp.strftime("%d %b %Y %H:%M"),
            "title": g.title,
            "event_type": "Operational Milestone",
            "description": g.description,
            "related_entity_id": g.primary_person_id,
            "related_entity_type": "Person",
            "location_name": loc.name if loc else g.location_id,
            "source_file": g.source_file,
            "source_record_id": g.id,
            "confidence": 0.98
        })

    # Subgraph for case
    graph_client = get_graph_client()
    subgraph = graph_client.get_neighbors(case_id, depth=1)

    # Log audit
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Case Opened",
        resource=f"Case:{case_id}",
        status="SUCCESS",
        details=f"Opened case docket: {case_obj.title}"
    )
    db.add(audit)
    db.commit()

    return {
        "id": case_obj.id,
        "title": case_obj.title,
        "description": case_obj.description,
        "status": case_obj.status,
        "priority": case_obj.priority,
        "lead_investigator": case_obj.lead_investigator,
        "created_date": case_obj.created_date.strftime("%d %b %Y") if case_obj.created_date else "01 Feb 2026",
        "associated_entities": entities_list,
        "entities": entities_list,
        "alerts": alerts_data,
        "timeline": timeline,
        "subgraph": subgraph
    }


@router.post("", response_model=Dict[str, Any])
@router.post("/", response_model=Dict[str, Any])
def create_case(
    payload: CaseCreateRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR])),
    db: Session = Depends(get_db)
):
    case_id = payload.id
    if not case_id:
        count = db.query(Case).count() + 1
        case_id = f"CASE-2026-{count:03d}"

    existing = db.query(Case).filter(Case.id == case_id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Case with ID {case_id} already exists")

    new_case = Case(
        id=case_id,
        title=payload.title,
        description=payload.description or "New investigative docket.",
        status=payload.status,
        priority=payload.priority,
        lead_investigator=payload.lead_investigator or current_user.full_name,
        created_date=datetime.now(timezone.utc)
    )
    db.add(new_case)

    # Audit
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Case Created",
        resource=f"Case:{case_id}",
        status="SUCCESS",
        details=f"Created case docket: {payload.title}"
    )
    db.add(audit)
    db.commit()

    return {
        "id": new_case.id,
        "title": new_case.title,
        "status": new_case.status,
        "priority": new_case.priority,
        "lead_investigator": new_case.lead_investigator,
        "created_date": new_case.created_date.strftime("%d %b %Y")
    }


@router.put("/{case_id}", response_model=Dict[str, Any])
def update_case(
    case_id: str,
    payload: CaseUpdateRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR])),
    db: Session = Depends(get_db)
):
    case_obj = db.query(Case).filter(Case.id == case_id).first()
    if not case_obj:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    if payload.title is not None:
        case_obj.title = payload.title
    if payload.description is not None:
        case_obj.description = payload.description
    if payload.status is not None:
        case_obj.status = payload.status
    if payload.priority is not None:
        case_obj.priority = payload.priority
    if payload.lead_investigator is not None:
        case_obj.lead_investigator = payload.lead_investigator

    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Case Updated",
        resource=f"Case:{case_id}",
        status="SUCCESS",
        details=f"Updated case {case_id} fields"
    )
    db.add(audit)
    db.commit()

    return {
        "id": case_obj.id,
        "title": case_obj.title,
        "status": case_obj.status,
        "priority": case_obj.priority,
        "lead_investigator": case_obj.lead_investigator
    }


@router.post("/{case_id}/associate", response_model=Dict[str, Any])
def associate_entity_with_case(
    case_id: str,
    payload: CaseAssociateRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR])),
    db: Session = Depends(get_db)
):
    case_obj = db.query(Case).filter(Case.id == case_id).first()
    if not case_obj:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    # If associating Alert, update alert case_id
    if payload.entity_type == "Alert":
        alt = db.query(Alert).filter(Alert.id == payload.entity_id).first()
        if alt:
            alt.case_id = case_id

    # Create CaseEntityAssociation record
    assoc = CaseEntityAssociation(
        case_id=case_id,
        entity_type=payload.entity_type,
        entity_id=payload.entity_id,
        role=payload.role
    )
    db.add(assoc)

    # Link in Graph
    graph_client = get_graph_client()
    graph_client.add_edge(case_id, payload.entity_id, "ASSOCIATED_WITH", {
        "role": payload.role,
        "type": payload.entity_type
    })

    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Entity Associated",
        resource=f"Case:{case_id}",
        status="SUCCESS",
        details=f"Associated {payload.entity_type} {payload.entity_id} ({payload.role}) with {case_id}"
    )
    db.add(audit)
    db.commit()

    return {
        "success": True,
        "case_id": case_id,
        "entity_type": payload.entity_type,
        "entity_id": payload.entity_id,
        "role": payload.role
    }


@router.delete("/{case_id}/associate/{entity_id}", response_model=Dict[str, Any])
def disassociate_entity_from_case(
    case_id: str,
    entity_id: str,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR])),
    db: Session = Depends(get_db)
):
    assoc = db.query(CaseEntityAssociation).filter(
        (CaseEntityAssociation.case_id == case_id) &
        (CaseEntityAssociation.entity_id == entity_id)
    ).first()
    if assoc:
        db.delete(assoc)

    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Entity Disassociated",
        resource=f"Case:{case_id}",
        status="SUCCESS",
        details=f"Disassociated entity {entity_id} from {case_id}"
    )
    db.add(audit)
    db.commit()

    return {"success": True, "case_id": case_id, "entity_id": entity_id}
