import pytest
import sys
import os
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.main import app

client = TestClient(app)


def test_auth_login():
    response = client.post("/api/auth/login", json={"username": "investigator", "password": "demo123"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "INVESTIGATOR"


def test_dashboard_metrics():
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    data = response.json()
    metrics = data["metrics"]
    assert metrics["total_persons"] >= 50
    assert metrics["active_cases"] >= 10
    assert metrics["network_connections"] >= 300
    assert metrics["active_alerts"] >= 20
    assert "DEMO ENVIRONMENT" in metrics["notice"]


def test_dynamic_person_profiles():
    # P001 vs P025 must return different data
    res1 = client.get("/api/person/P001")
    res2 = client.get("/api/person/P025")
    assert res1.status_code == 200
    assert res2.status_code == 200

    d1 = res1.json()
    d2 = res2.json()

    assert d1["id"] == "P001"
    assert d2["id"] == "P025"
    assert d1["full_name"] != d2["full_name"]
    assert d1["community_id"] != d2["community_id"]

    # Timelines must also be different
    time1 = client.get("/api/person/P001/timeline").json()
    time2 = client.get("/api/person/P025/timeline").json()
    assert len(time1) > 0
    assert len(time2) > 0
    assert time1[0]["id"] != time2[0]["id"]


def test_search_endpoint():
    res = client.get("/api/search?q=P014")
    assert res.status_code == 200
    data = res.json()
    assert len(data["results"]) >= 1
    assert any(r["id"] == "P014" for r in data["results"])


def test_ai_assistant_grounded_citations():
    res = client.post("/api/ai/query", json={
        "question": "What are the strongest observed connections?",
        "entity_id": "P014"
    })
    assert res.status_code == 200
    data = res.json()
    assert "P014" in data["grounded_entities"]
    assert len(data["evidence_citations"]) > 0
    assert "Requires investigator" in data["answer"] or "investigator verification" in data["answer"]


def test_network_entity_endpoints():
    res_comm = client.get("/api/network/P014/communities")
    assert res_comm.status_code == 200
    assert "community" in res_comm.json()

    res_cent = client.get("/api/network/P014/centrality")
    assert res_cent.status_code == 200
    assert "metrics" in res_cent.json()
    assert res_cent.json()["metrics"]["network_importance"] > 0


def test_analyze_endpoint():
    res = client.post("/api/analyze", json={"entity_id": "P014", "case_id": "CASE-2026-001"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "COMPLETED"
    assert data["entity_id"] == "P014"
    assert "analytical_summary" in data
    assert "Requires investigator review" in data["notice"]


def test_cases_and_demo_case():
    res = client.get("/api/cases")
    assert res.status_code == 200
    cases = res.json()
    assert len(cases) >= 20

    res_demo = client.get("/api/cases/CASE-2026-001")
    assert res_demo.status_code == 200
    demo_data = res_demo.json()
    assert demo_data["id"] == "CASE-2026-001"
    assert len(demo_data["entities"]) >= 10

