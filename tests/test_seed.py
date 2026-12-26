import pytest
import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.database.connection import SessionLocal
from app.models.entities import Person, Phone, Vehicle, Location, Organization, BankAccount, Case
from app.models.activities import CallRecord, FinancialTransaction, LocationEvent
from app.models.intelligence import Alert, GraphEdgeRecord


def test_seed_minimum_counts():
    db = SessionLocal()
    try:
        assert db.query(Person).count() >= 50, "Persons must be >= 50"
        assert db.query(Phone).count() >= 50, "Phones must be >= 50"
        assert db.query(Vehicle).count() >= 30, "Vehicles must be >= 30"
        assert db.query(Location).count() >= 25, "Locations must be >= 25"
        assert db.query(Organization).count() >= 15, "Organizations must be >= 15"
        assert db.query(BankAccount).count() >= 40, "Bank accounts must be >= 40"
        assert db.query(Case).count() >= 20, "Cases must be >= 20"
        assert db.query(CallRecord).count() >= 150, "Call records must be >= 150"
        assert db.query(FinancialTransaction).count() >= 100, "Transactions must be >= 100"
        assert db.query(LocationEvent).count() >= 100, "Surveillance events must be >= 100"
        assert db.query(Alert).count() >= 30, "Alerts must be >= 30"
        assert db.query(GraphEdgeRecord).count() >= 300, "Graph relationships must be >= 300"
    finally:
        db.close()


def test_internal_consistency():
    db = SessionLocal()
    try:
        # Check call records reference valid persons
        calls = db.query(CallRecord).limit(20).all()
        for c in calls:
            caller = db.query(Person).filter(Person.id == c.caller_person_id).first()
            receiver = db.query(Person).filter(Person.id == c.receiver_person_id).first()
            assert caller is not None, f"Caller {c.caller_person_id} not found"
            assert receiver is not None, f"Receiver {c.receiver_person_id} not found"

        # Check vehicle owners reference valid persons
        vehicles = db.query(Vehicle).limit(10).all()
        for v in vehicles:
            if v.registered_owner_id:
                owner = db.query(Person).filter(Person.id == v.registered_owner_id).first()
                assert owner is not None, f"Owner {v.registered_owner_id} not found"

        # Check Flagship Case CASE-2026-001 exists
        demo_case = db.query(Case).filter(Case.id == "CASE-2026-001").first()
        assert demo_case is not None, "CASE-2026-001 must exist"
    finally:
        db.close()
