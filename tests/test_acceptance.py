import pytest
import sys
import os

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import SessionLocal
from app.models import (
    Person, Phone, Vehicle, Location, Organization, BankAccount,
    Case, CallRecord, FinancialTransaction, LocationEvent, GeneralEvent,
    Alert, GraphEdgeRecord
)

client = TestClient(app)


def test_acceptance_data_counts():
    """Section 46 Acceptance: Verify minimum synthetic data counts"""
    db = SessionLocal()
    try:
        assert db.query(Person).count() >= 50, "Persons must be >= 50"
        assert db.query(Phone).count() >= 50, "Phones must be >= 50"
        assert db.query(Vehicle).count() >= 30, "Vehicles must be >= 30"
        assert db.query(Location).count() >= 25, "Locations must be >= 25"
        assert db.query(Organization).count() >= 15, "Organizations must be >= 15"
        assert db.query(BankAccount).count() >= 40, "Bank accounts must be >= 40"
        assert db.query(Case).count() >= 20, "Cases must be >= 20"
        assert db.query(GeneralEvent).count() >= 100, "Events must be >= 100"
        assert db.query(CallRecord).count() >= 150, "Calls must be >= 150"
        assert db.query(FinancialTransaction).count() >= 100, "Transactions must be >= 100"
        assert db.query(LocationEvent).count() >= 100, "Location events must be >= 100"
        assert db.query(Alert).count() >= 30, "Alerts must be >= 30"
        assert db.query(GraphEdgeRecord).count() >= 300, "Relationships must be >= 300"
    finally:
        db.close()


def test_acceptance_dynamic_persons():
    """Section 46 Acceptance: P001, P002, P014, P025, P040 have different data"""
    p_ids = ["P001", "P002", "P014", "P025", "P040"]
    profiles = {}
    timelines = {}
    networks = {}
    evidences = {}
    analytics = {}

    for pid in p_ids:
        res_p = client.get(f"/api/person/{pid}")
        assert res_p.status_code == 200
        profiles[pid] = res_p.json()

        res_t = client.get(f"/api/person/{pid}/timeline")
        assert res_t.status_code == 200
        timelines[pid] = res_t.json()

        res_n = client.get(f"/api/person/{pid}/network")
        assert res_n.status_code == 200
        networks[pid] = res_n.json()

        res_e = client.get(f"/api/person/{pid}/evidence")
        assert res_e.status_code == 200
        evidences[pid] = res_e.json()

        res_a = client.get(f"/api/person/{pid}/analytics")
        assert res_a.status_code == 200
        analytics[pid] = res_a.json()

    # Assert names are all distinct
    names = [profiles[p]["full_name"] for p in p_ids]
    assert len(names) == len(set(names)), "All tested persons must have distinct names"

    # Assert communities are distinct across groups
    assert profiles["P001"]["community_id"] == "Community_A"
    assert profiles["P014"]["community_id"] == "Community_B"
    assert profiles["P025"]["community_id"] == "Community_B"
    assert profiles["P040"]["community_id"] == "Community_D"

    # Assert network sizes / neighbor IDs are different
    n_p001_nodes = {n["id"] for n in networks["P001"]["nodes"]}
    n_p040_nodes = {n["id"] for n in networks["P040"]["nodes"]}
    assert n_p001_nodes != n_p040_nodes

    # Assert timelines are entity-specific
    t_p001_ids = [e["id"] for e in timelines["P001"]]
    t_p025_ids = [e["id"] for e in timelines["P025"]]
    assert t_p001_ids != t_p025_ids

    # Assert importance score for hub node P014 is high
    assert analytics["P014"]["network_importance"] >= 0.20


def test_acceptance_dynamic_cases():
    """Section 46 Acceptance: CASE-2026-001 and CASE-2026-002 have different data"""
    c1 = client.get("/api/cases/CASE-2026-001").json()
    c2 = client.get("/api/cases/CASE-2026-002").json()

    assert c1["id"] == "CASE-2026-001"
    assert c2["id"] == "CASE-2026-002"
    assert c1["title"] != c2["title"]
    assert len(c1["associated_entities"]) >= 10
    assert c1["associated_entities"] != c2["associated_entities"]


def test_acceptance_ai_grounded_different_responses():
    """Section 46 Acceptance: Same question to P001 and P025 generates answers grounded in their distinct data"""
    res1 = client.post("/api/ai/query", json={
        "question": "What are the strongest observed connections?",
        "entity_id": "P001"
    })
    res2 = client.post("/api/ai/query", json={
        "question": "What are the strongest observed connections?",
        "entity_id": "P025"
    })

    assert res1.status_code == 200
    assert res2.status_code == 200

    d1 = res1.json()
    d2 = res2.json()

    assert "P001" in d1["grounded_entities"]
    assert "P025" in d2["grounded_entities"]
    assert d1["answer"] != d2["answer"]
    assert d1["evidence_citations"] != d2["evidence_citations"]


def test_acceptance_reports_generation():
    """Section 46 Acceptance: Report generation for entity and case"""
    res_p_report = client.post("/api/reports", json={
        "entity_id": "P014",
        "case_id": "CASE-2026-001",
        "report_type": "investigative_dossier"
    })
    assert res_p_report.status_code == 200
    r_data = res_p_report.json()
    assert r_data["entity_id"] == "P014"
    assert "DEMO ENVIRONMENT" in r_data["header"]["demo_notice"]
    assert len(r_data["evidence_provenance"]) > 0
