from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional

from app.database.connection import get_db
from app.database.neo4j_client import get_graph_client
from app.models.entities import Person, Phone, Vehicle, Location, Organization, BankAccount, Case
from app.models.activities import (
    CallRecord, FinancialTransaction, LocationEvent, CaseEntityAssociation, GeneralEvent
)
from app.models.intelligence import Alert

router = APIRouter(prefix="/entities", tags=["Entity Lookup"])


@router.get("", response_model=List[Dict[str, Any]])
@router.get("/", response_model=List[Dict[str, Any]])
def list_entities(
    entity_type: Optional[str] = Query(None, description="Filter by entity type (Person, Phone, Vehicle, Location, Organization, Account, Case)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List intelligence entities across registries with optional type filtering."""
    results = []
    t = entity_type.strip().lower() if entity_type else None

    # Persons
    if not t or t in ("person", "persons"):
        for p in db.query(Person).offset(offset).limit(limit).all():
            results.append({
                "id": p.id,
                "type": "Person",
                "name": p.full_name,
                "alias": p.alias,
                "occupation": p.occupation,
                "community_id": p.community_id,
                "network_importance": round(p.network_importance, 2),
                "review_status": p.review_status
            })

    # Phones
    if not t or t in ("phone", "phones"):
        for ph in db.query(Phone).offset(offset).limit(limit).all():
            results.append({
                "id": ph.id,
                "type": "Phone",
                "name": ph.phone_number,
                "carrier": ph.carrier,
                "registered_owner_id": ph.registered_owner_id
            })

    # Vehicles
    if not t or t in ("vehicle", "vehicles"):
        for v in db.query(Vehicle).offset(offset).limit(limit).all():
            results.append({
                "id": v.id,
                "type": "Vehicle",
                "name": f"{v.make} {v.model} ({v.license_plate})",
                "license_plate": v.license_plate,
                "make": v.make,
                "model": v.model,
                "color": v.color,
                "registered_owner_id": v.registered_owner_id
            })

    # Locations
    if not t or t in ("location", "locations"):
        for l in db.query(Location).offset(offset).limit(limit).all():
            results.append({
                "id": l.id,
                "type": "Location",
                "name": l.name,
                "city": l.city,
                "location_type": l.location_type,
                "coordinates": f"{l.latitude}, {l.longitude}"
            })

    # Organizations
    if not t or t in ("organization", "organizations", "org", "orgs"):
        for o in db.query(Organization).offset(offset).limit(limit).all():
            results.append({
                "id": o.id,
                "type": "Organization",
                "name": o.name,
                "org_type": o.org_type,
                "registration_number": o.registration_number,
                "primary_contact_person_id": o.primary_contact_person_id
            })

    # Bank Accounts
    if not t or t in ("account", "accounts", "bank_account", "bank_accounts"):
        for a in db.query(BankAccount).offset(offset).limit(limit).all():
            results.append({
                "id": a.id,
                "type": "Account",
                "name": f"{a.bank_name} ({a.account_number})",
                "account_number": a.account_number,
                "bank_name": a.bank_name,
                "currency": a.currency,
                "owner_person_id": a.owner_person_id,
                "owner_org_id": a.owner_org_id
            })

    # Cases
    if not t or t in ("case", "cases"):
        for c in db.query(Case).offset(offset).limit(limit).all():
            results.append({
                "id": c.id,
                "type": "Case",
                "name": c.title,
                "status": c.status,
                "priority": c.priority,
                "lead_investigator": c.lead_investigator
            })

    return results[:limit]


@router.get("/{entity_id}", response_model=Dict[str, Any])
def get_entity_details(entity_id: str, db: Session = Depends(get_db)):
    graph_client = get_graph_client()

    # 1. Person
    person = db.query(Person).filter(Person.id == entity_id).first()
    if person:
        sub = graph_client.get_neighbors(entity_id, depth=1)
        connections_count = max(len(sub.get("nodes", [])) - 1, 0) if sub.get("nodes") else 0

        cases_count = db.query(CaseEntityAssociation).filter(
            CaseEntityAssociation.entity_type == "Person",
            CaseEntityAssociation.entity_id == entity_id
        ).count()
        vehicles_count = db.query(Vehicle).filter(Vehicle.registered_owner_id == entity_id).count()
        locations_count = db.query(LocationEvent).filter(LocationEvent.person_id == entity_id).count()
        calls_count = db.query(CallRecord).filter(
            (CallRecord.caller_person_id == entity_id) | (CallRecord.receiver_person_id == entity_id)
        ).count()
        tx_count = db.query(FinancialTransaction).filter(
            (FinancialTransaction.sender_person_id == entity_id) | (FinancialTransaction.receiver_person_id == entity_id)
        ).count()
        alerts_count = db.query(Alert).filter(Alert.entity_id == entity_id).count()
        orgs_count = db.query(Organization).filter(Organization.primary_contact_person_id == entity_id).count()

        # Evidence records count (calls + tx + surveillance + general events)
        evidence_count = calls_count + tx_count + locations_count

        return {
            "type": "Person",
            "id": person.id,
            "name": person.full_name,
            "details": {
                "name": person.full_name,
                "id": person.id,
                "network_importance": round(person.network_importance, 2),
                "connections": connections_count,
                "cases": cases_count,
                "locations": locations_count,
                "vehicles": vehicles_count,
                "organizations": orgs_count,
                "communications": calls_count,
                "transactions": tx_count,
                "alerts": alerts_count,
                "evidence": evidence_count,
                "alias": person.alias,
                "occupation": person.occupation,
                "community": person.community_id,
                "review_status": person.review_status,
                "address": person.address,
                "national_id": person.national_id,
                "degree_centrality": round(person.degree_centrality, 3),
                "betweenness_centrality": round(person.betweenness_centrality, 3),
                "pagerank": round(person.pagerank, 3)
            },
            "subgraph": sub
        }

    # 2. Vehicle
    veh = db.query(Vehicle).filter(Vehicle.id == entity_id).first()
    if veh:
        owner = db.query(Person).filter(Person.id == veh.registered_owner_id).first()
        sightings = db.query(LocationEvent).filter(LocationEvent.vehicle_id == entity_id).all()
        sub = graph_client.get_neighbors(entity_id, depth=1)
        sighting_locations = [s.location_id for s in sightings[:5]]
        return {
            "type": "Vehicle",
            "id": veh.id,
            "name": f"{veh.make} {veh.model} ({veh.license_plate})",
            "details": {
                "license_plate": veh.license_plate,
                "make": veh.make,
                "model": veh.model,
                "color": veh.color,
                "year": veh.year,
                "vin": veh.vin,
                "registered_owner": owner.full_name if owner else veh.registered_owner_id,
                "owner_id": veh.registered_owner_id,
                "surveillance_sightings_count": len(sightings),
                "recent_locations": ", ".join(sighting_locations) if sighting_locations else "None logged"
            },
            "subgraph": sub
        }

    # 3. Location
    loc = db.query(Location).filter(Location.id == entity_id).first()
    if loc:
        sightings = db.query(LocationEvent).filter(LocationEvent.location_id == entity_id).all()
        observed_people = list({s.person_id for s in sightings if s.person_id})[:5]
        sub = graph_client.get_neighbors(entity_id, depth=1)
        return {
            "type": "Location",
            "id": loc.id,
            "name": loc.name,
            "details": {
                "address": loc.address,
                "city": loc.city,
                "location_type": loc.location_type,
                "coordinates": f"{loc.latitude}, {loc.longitude}",
                "recorded_events_count": len(sightings),
                "observed_visitors_sample": ", ".join(observed_people) if observed_people else "None logged"
            },
            "subgraph": sub
        }

    # 4. Phone
    ph = db.query(Phone).filter(Phone.id == entity_id).first()
    if ph:
        owner = db.query(Person).filter(Person.id == ph.registered_owner_id).first()
        calls_count = db.query(CallRecord).filter(
            (CallRecord.caller_phone_id == entity_id) | (CallRecord.receiver_phone_id == entity_id)
        ).count()
        sub = graph_client.get_neighbors(entity_id, depth=1)
        return {
            "type": "Phone",
            "id": ph.id,
            "name": ph.phone_number,
            "details": {
                "phone_number": ph.phone_number,
                "carrier": ph.carrier,
                "imei": ph.imei,
                "imsi": ph.imsi,
                "subscriber": owner.full_name if owner else ph.registered_owner_id,
                "subscriber_id": ph.registered_owner_id,
                "call_records_count": calls_count
            },
            "subgraph": sub
        }

    # 5. Organization
    org = db.query(Organization).filter(Organization.id == entity_id).first()
    if org:
        contact = db.query(Person).filter(Person.id == org.primary_contact_person_id).first()
        accounts_count = db.query(BankAccount).filter(BankAccount.owner_org_id == entity_id).count()
        sub = graph_client.get_neighbors(entity_id, depth=1)
        return {
            "type": "Organization",
            "id": org.id,
            "name": org.name,
            "details": {
                "org_type": org.org_type,
                "registration_number": org.registration_number,
                "registered_address": org.registered_address,
                "primary_contact": contact.full_name if contact else org.primary_contact_person_id,
                "contact_id": org.primary_contact_person_id,
                "linked_accounts_count": accounts_count
            },
            "subgraph": sub
        }

    # 6. Bank Account
    acc = db.query(BankAccount).filter(BankAccount.id == entity_id).first()
    if acc:
        owner_p = db.query(Person).filter(Person.id == acc.owner_person_id).first() if acc.owner_person_id else None
        tx_count = db.query(FinancialTransaction).filter(
            (FinancialTransaction.sender_account_id == entity_id) | (FinancialTransaction.receiver_account_id == entity_id)
        ).count()
        sub = graph_client.get_neighbors(entity_id, depth=1)
        return {
            "type": "Account",
            "id": acc.id,
            "name": f"{acc.bank_name} ({acc.account_number})",
            "details": {
                "account_number": acc.account_number,
                "bank_name": acc.bank_name,
                "iban": acc.iban,
                "currency": acc.currency,
                "balance": f"${acc.balance:,.2f}",
                "owner": owner_p.full_name if owner_p else (acc.owner_org_id or "Undisclosed"),
                "transactions_count": tx_count
            },
            "subgraph": sub
        }

    # 7. Case
    c = db.query(Case).filter(Case.id == entity_id).first()
    if c:
        assoc_count = db.query(CaseEntityAssociation).filter(CaseEntityAssociation.case_id == entity_id).count()
        alerts_count = db.query(Alert).filter(Alert.case_id == entity_id).count()
        sub = graph_client.get_neighbors(entity_id, depth=1)
        return {
            "type": "Case",
            "id": c.id,
            "name": c.title,
            "details": {
                "status": c.status,
                "priority": c.priority,
                "investigator": c.lead_investigator,
                "created_date": c.created_date.strftime("%d %b %Y"),
                "description": c.description,
                "linked_entities_count": assoc_count,
                "active_alerts_count": alerts_count
            },
            "subgraph": sub
        }

    # 8. Event
    ev = db.query(GeneralEvent).filter(GeneralEvent.id == entity_id).first()
    if ev:
        sub = graph_client.get_neighbors(entity_id, depth=1)
        return {
            "type": "Event",
            "id": ev.id,
            "name": ev.title,
            "details": {
                "title": ev.title,
                "description": ev.description,
                "timestamp": ev.timestamp.strftime("%Y-%m-%d %H:%M UTC") if ev.timestamp else "",
                "case_id": ev.case_id,
                "location_id": ev.location_id,
                "primary_person_id": ev.primary_person_id,
                "source_file": ev.source_file
            },
            "subgraph": sub
        }

    raise HTTPException(status_code=404, detail=f"Entity {entity_id} not found across intelligence databases")
