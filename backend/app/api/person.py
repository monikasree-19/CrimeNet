from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List

from app.database.connection import get_db
from app.database.neo4j_client import get_graph_client
from app.models.entities import Person, Case, Vehicle, Location, Phone, Organization, BankAccount
from app.models.activities import (
    CallRecord, FinancialTransaction, LocationEvent, CaseEntityAssociation, GeneralEvent
)
from app.models.intelligence import Alert, GraphEdgeRecord, AuditLog
from app.models.user import User
from app.auth.security import get_current_user
from app.schemas.schemas import PersonDetail, TimelineEventSchema, RelationshipDetailSchema

router = APIRouter(prefix="/person", tags=["Person Investigation"])


@router.get("/{person_id}", response_model=Dict[str, Any])
def get_person_details(person_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail=f"Person with ID {person_id} not found")

    # Counts
    cases_count = db.query(CaseEntityAssociation).filter(
        CaseEntityAssociation.entity_type == "Person",
        CaseEntityAssociation.entity_id == person_id
    ).count()

    vehicles_count = db.query(Vehicle).filter(Vehicle.registered_owner_id == person_id).count()
    locations_count = db.query(LocationEvent).filter(LocationEvent.person_id == person_id).count()
    calls_count = db.query(CallRecord).filter(
        (CallRecord.caller_person_id == person_id) | (CallRecord.receiver_person_id == person_id)
    ).count()
    tx_count = db.query(FinancialTransaction).filter(
        (FinancialTransaction.sender_person_id == person_id) | (FinancialTransaction.receiver_person_id == person_id)
    ).count()
    alerts_count = db.query(Alert).filter(Alert.entity_id == person_id).count()

    graph_client = get_graph_client()
    subgraph = graph_client.get_neighbors(person_id, depth=1)
    connections_count = len(subgraph.get("nodes", [])) - 1 if subgraph.get("nodes") else 0

    # Audit log entry for person viewed
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Person Viewed",
        resource=f"Person:{person_id}",
        status="SUCCESS",
        details=f"Viewed profile of {person.full_name}"
    )
    db.add(audit)
    db.commit()

    return {
        "id": person.id,
        "first_name": person.first_name,
        "last_name": person.last_name,
        "full_name": person.full_name,
        "alias": person.alias,
        "date_of_birth": person.date_of_birth,
        "national_id": person.national_id,
        "occupation": person.occupation,
        "address": person.address,
        "community_id": person.community_id,
        "network_importance": round(person.network_importance, 2),
        "degree_centrality": round(person.degree_centrality, 3),
        "betweenness_centrality": round(person.betweenness_centrality, 3),
        "pagerank": round(person.pagerank, 3),
        "activity_score": round(person.activity_score, 2),
        "review_status": person.review_status,
        "notes": person.notes,
        "counts": {
            "connections": max(connections_count, 1),
            "cases": cases_count,
            "vehicles": vehicles_count,
            "locations": locations_count,
            "communications": calls_count,
            "transactions": tx_count,
            "alerts": alerts_count
        }
    }


@router.get("/{person_id}/network", response_model=Dict[str, Any])
def get_person_network(person_id: str, depth: int = 1, db: Session = Depends(get_db)):
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    graph_client = get_graph_client()
    data = graph_client.get_neighbors(person_id, depth=depth)
    return data


@router.get("/{person_id}/timeline", response_model=List[TimelineEventSchema])
def get_person_timeline(person_id: str, db: Session = Depends(get_db)):
    events = []

    # 1. Call Records
    cdrs = db.query(CallRecord).filter(
        (CallRecord.caller_person_id == person_id) | (CallRecord.receiver_person_id == person_id)
    ).all()
    for c in cdrs:
        is_caller = (c.caller_person_id == person_id)
        other_p = c.receiver_person_id if is_caller else c.caller_person_id
        action_verb = "Outbound Call to" if is_caller else "Inbound Call from"
        events.append(TimelineEventSchema(
            id=c.id,
            timestamp=c.timestamp,
            formatted_date=c.timestamp.strftime("%d %b %Y %H:%M"),
            title=f"{action_verb} {other_p}",
            event_type="Communication (CDR)",
            description=f"Recorded telecom session duration: {c.duration_seconds}s via tower {c.cell_tower_id}.",
            related_entity_id=other_p,
            related_entity_type="Person",
            source_file=c.source_file,
            source_record_id=c.id,
            confidence=c.confidence
        ))

    # 2. Financial Transactions
    txs = db.query(FinancialTransaction).filter(
        (FinancialTransaction.sender_person_id == person_id) | (FinancialTransaction.receiver_person_id == person_id)
    ).all()
    for t in txs:
        is_sender = (t.sender_person_id == person_id)
        other_p = t.receiver_person_id if is_sender else t.sender_person_id
        action_verb = "Dispatched Wire Transfer to" if is_sender else "Received Funds Transfer from"
        events.append(TimelineEventSchema(
            id=t.id,
            timestamp=t.timestamp,
            formatted_date=t.timestamp.strftime("%d %b %Y %H:%M"),
            title=f"{action_verb} {other_p}",
            event_type="Financial Transaction",
            description=f"{t.transaction_type} of ${t.amount:,.2f} {t.currency}.",
            related_entity_id=other_p,
            related_entity_type="Person",
            source_file=t.source_file,
            source_record_id=t.id,
            confidence=t.confidence
        ))

    # 3. Location / Surveillance Events
    survs = db.query(LocationEvent).filter(LocationEvent.person_id == person_id).all()
    for s in survs:
        loc = db.query(Location).filter(Location.id == s.location_id).first()
        loc_name = loc.name if loc else s.location_id
        events.append(TimelineEventSchema(
            id=s.id,
            timestamp=s.timestamp,
            formatted_date=s.timestamp.strftime("%d %b %Y %H:%M"),
            title=f"Surveillance Detection at {loc_name}",
            event_type="Surveillance Intercept",
            description=f"{s.event_type} registered subject and associated vehicle {s.vehicle_id or 'N/A'}.",
            related_entity_id=s.location_id,
            related_entity_type="Location",
            location_name=loc_name,
            source_file=s.source_file,
            source_record_id=s.id,
            confidence=s.confidence
        ))

    # 4. Case Associations
    case_assocs = db.query(CaseEntityAssociation).filter(
        CaseEntityAssociation.entity_type == "Person",
        CaseEntityAssociation.entity_id == person_id
    ).all()
    for ca in case_assocs:
        case_obj = db.query(Case).filter(Case.id == ca.case_id).first()
        if case_obj:
            events.append(TimelineEventSchema(
                id=f"CASE_EVT_{ca.id}",
                timestamp=case_obj.created_date,
                formatted_date=case_obj.created_date.strftime("%d %b %Y"),
                title=f"Linked to Case: {case_obj.title}",
                event_type="Case Association",
                description=f"Formally cross-referenced in intelligence inquiry under role: {ca.role}.",
                related_entity_id=case_obj.id,
                related_entity_type="Case",
                source_file=f"CASE_FILE_{case_obj.id}.json",
                source_record_id=case_obj.id,
                confidence=0.98
            ))

    # Sort descending by timestamp
    events.sort(key=lambda x: x.timestamp, reverse=True)
    return events


@router.get("/{person_id}/relationships", response_model=List[Dict[str, Any]])
def get_person_relationships(person_id: str, db: Session = Depends(get_db)):
    records = db.query(GraphEdgeRecord).filter(
        (GraphEdgeRecord.source_id == person_id) | (GraphEdgeRecord.target_id == person_id)
    ).all()

    results = []
    for r in records:
        is_source = (r.source_id == person_id)
        other_id = r.target_id if is_source else r.source_id
        other_type = r.target_type if is_source else r.source_type
        direction = "OUTGOING" if is_source else "INCOMING"

        results.append({
            "edge_id": r.id,
            "connected_entity_id": other_id,
            "connected_entity_type": other_type,
            "relationship_type": r.relationship,
            "direction": direction,
            "confidence": r.confidence,
            "source_file": r.source_file,
            "source_record_id": r.source_record_id,
            "timestamp": r.timestamp.isoformat() if r.timestamp else None
        })
    return results


@router.get("/{person_id}/evidence", response_model=List[Dict[str, Any]])
def get_person_evidence(person_id: str, db: Session = Depends(get_db)):
    evidence = []

    # CDRs
    cdrs = db.query(CallRecord).filter(
        (CallRecord.caller_person_id == person_id) | (CallRecord.receiver_person_id == person_id)
    ).limit(10).all()
    for c in cdrs:
        evidence.append({
            "evidence_id": c.id,
            "type": "Telecommunications CDR",
            "source_file": c.source_file,
            "confidence": f"{int(c.confidence * 100)}%",
            "date": c.timestamp.strftime("%d %b %Y %H:%M"),
            "summary": f"Duration: {c.duration_seconds}s | Tower: {c.cell_tower_id} | Interlocutor: {c.receiver_person_id if c.caller_person_id == person_id else c.caller_person_id}"
        })

    # Surveillance
    survs = db.query(LocationEvent).filter(LocationEvent.person_id == person_id).limit(10).all()
    for s in survs:
        evidence.append({
            "evidence_id": s.id,
            "type": "Surveillance / Sensor Intercept",
            "source_file": s.source_file,
            "confidence": f"{int(s.confidence * 100)}%",
            "date": s.timestamp.strftime("%d %b %Y %H:%M"),
            "summary": f"{s.event_type} at location {s.location_id} with vehicle {s.vehicle_id or 'N/A'}"
        })

    # Banking
    txs = db.query(FinancialTransaction).filter(
        (FinancialTransaction.sender_person_id == person_id) | (FinancialTransaction.receiver_person_id == person_id)
    ).limit(10).all()
    for t in txs:
        evidence.append({
            "evidence_id": t.id,
            "type": "Banking Wire Record",
            "source_file": t.source_file,
            "confidence": f"{int(t.confidence * 100)}%",
            "date": t.timestamp.strftime("%d %b %Y %H:%M"),
            "summary": f"Wire transfer of ${t.amount:,.2f} {t.currency} via account {t.sender_account_id}"
        })

    return evidence


@router.get("/{person_id}/analytics", response_model=Dict[str, Any])
def get_person_analytics(person_id: str, db: Session = Depends(get_db)):
    person = db.query(Person).filter(Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    # Radar breakdown metrics for Recharts
    radar_data = [
        {"subject": "Degree Centrality", "value": round(person.degree_centrality * 100, 1), "fullMark": 100},
        {"subject": "Betweenness", "value": round(person.betweenness_centrality * 100, 1), "fullMark": 100},
        {"subject": "PageRank", "value": round(person.pagerank * 200, 1), "fullMark": 100},
        {"subject": "Activity Score", "value": round(person.activity_score * 100, 1), "fullMark": 100},
        {"subject": "Cluster Alignment", "value": 75.0, "fullMark": 100}
    ]

    return {
        "id": person.id,
        "name": person.full_name,
        "community_id": person.community_id,
        "network_importance": round(person.network_importance, 2),
        "composite_network_importance": round(person.network_importance, 2),
        "formula": "0.30 × Degree + 0.35 × Betweenness + 0.20 × PageRank + 0.15 × Activity",
        "scores": {
            "degree_centrality": round(person.degree_centrality, 3),
            "betweenness_centrality": round(person.betweenness_centrality, 3),
            "pagerank": round(person.pagerank, 3),
            "activity_score": round(person.activity_score, 2)
        },
        "radar_breakdown": radar_data
    }
