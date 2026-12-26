from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Dict, Any, List

from app.database.connection import get_db
from app.models.entities import Person, Phone, Vehicle, Location, Organization, BankAccount, Case
from app.schemas.schemas import GlobalSearchResponse, SearchResultItem

router = APIRouter(prefix="/search", tags=["Global Search"])


@router.get("", response_model=GlobalSearchResponse)
def global_search(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    term = f"%{q.strip()}%"
    results: List[SearchResultItem] = []

    # 1. Persons
    persons = db.query(Person).filter(
        or_(
            Person.id.ilike(term),
            Person.first_name.ilike(term),
            Person.last_name.ilike(term),
            Person.alias.ilike(term)
        )
    ).limit(8).all()
    for p in persons:
        results.append(SearchResultItem(
            id=p.id,
            type="Person",
            title=p.full_name,
            subtitle=f"{p.id} • {p.occupation or 'Unknown'} • {p.community_id}",
            badge=f"Imp: {p.network_importance:.2f}",
            url=f"/person/{p.id}"
        ))

    # 2. Cases
    cases = db.query(Case).filter(
        or_(
            Case.id.ilike(term),
            Case.title.ilike(term),
            Case.lead_investigator.ilike(term)
        )
    ).limit(8).all()
    for c in cases:
        results.append(SearchResultItem(
            id=c.id,
            type="Case",
            title=c.title,
            subtitle=f"{c.id} • Lead: {c.lead_investigator}",
            badge=c.status,
            url=f"/cases/{c.id}"
        ))

    # 3. Vehicles
    vehicles = db.query(Vehicle).filter(
        or_(
            Vehicle.id.ilike(term),
            Vehicle.license_plate.ilike(term),
            Vehicle.make.ilike(term),
            Vehicle.model.ilike(term),
            Vehicle.vin.ilike(term)
        )
    ).limit(5).all()
    for v in vehicles:
        results.append(SearchResultItem(
            id=v.id,
            type="Vehicle",
            title=f"{v.make} {v.model}",
            subtitle=f"{v.id} • Plate: {v.license_plate} • Color: {v.color}",
            badge="Asset",
            url=f"/entity/{v.id}"
        ))

    # 4. Locations
    locations = db.query(Location).filter(
        or_(
            Location.id.ilike(term),
            Location.name.ilike(term),
            Location.city.ilike(term),
            Location.location_type.ilike(term)
        )
    ).limit(5).all()
    for l in locations:
        results.append(SearchResultItem(
            id=l.id,
            type="Location",
            title=l.name,
            subtitle=f"{l.id} • {l.location_type} • {l.city}",
            badge="Facility",
            url=f"/entity/{l.id}"
        ))

    # 5. Phones
    phones = db.query(Phone).filter(
        or_(
            Phone.id.ilike(term),
            Phone.phone_number.ilike(term),
            Phone.imei.ilike(term)
        )
    ).limit(5).all()
    for ph in phones:
        results.append(SearchResultItem(
            id=ph.id,
            type="Phone",
            title=ph.phone_number,
            subtitle=f"{ph.id} • Carrier: {ph.carrier}",
            badge="Device",
            url=f"/entity/{ph.id}"
        ))

    # 6. Organizations
    orgs = db.query(Organization).filter(
        or_(
            Organization.id.ilike(term),
            Organization.name.ilike(term),
            Organization.registration_number.ilike(term)
        )
    ).limit(5).all()
    for o in orgs:
        results.append(SearchResultItem(
            id=o.id,
            type="Organization",
            title=o.name,
            subtitle=f"{o.id} • {o.org_type} • Reg: {o.registration_number}",
            badge="Corporate",
            url=f"/entity/{o.id}"
        ))

    # 7. Bank Accounts
    accounts = db.query(BankAccount).filter(
        or_(
            BankAccount.id.ilike(term),
            BankAccount.account_number.ilike(term),
            BankAccount.bank_name.ilike(term)
        )
    ).limit(5).all()
    for acc in accounts:
        results.append(SearchResultItem(
            id=acc.id,
            type="Account",
            title=f"{acc.bank_name} - {acc.account_number}",
            subtitle=f"{acc.id} • Currency: {acc.currency}",
            badge="Banking",
            url=f"/entity/{acc.id}"
        ))

    return GlobalSearchResponse(
        query=q,
        results=results,
        total_matches=len(results)
    )
