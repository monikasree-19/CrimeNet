"""
Phase 4 Backend API Acceptance Verification Script
Tests all required endpoints with at least two distinct IDs each.
Verifies that responses differ appropriately and match the seeded dataset.
"""

import sys
import os
import json
from fastapi.testclient import TestClient

# Ensure backend package is in path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.main import app

client = TestClient(app)


def test_all_endpoints():
    print("=" * 70)
    print("PHASE 4: FASTAPI BACKEND API ACCEPTANCE VERIFICATION")
    print("=" * 70)

    passed = 0
    total = 0

    def check(name, condition, detail=""):
        nonlocal passed, total
        total += 1
        status = "PASS" if condition else "FAIL"
        if condition:
            passed += 1
            print(f"[{status}] {name:<45} {detail}")
        else:
            print(f"[{status}] {name:<45} FAILED: {detail}")
            assert condition, f"{name} failed: {detail}"

    # 1. POST /api/auth/login
    resp = client.post("/api/auth/login", json={"username": "investigator", "password": "demo123"})
    check("1. POST /api/auth/login (demo123)", resp.status_code == 200 and "access_token" in resp.json(), f"Token received, role={resp.json().get('role')}")
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    resp_bad = client.post("/api/auth/login", json={"username": "investigator", "password": "wrongpassword"})
    check("1b. POST /api/auth/login (bad pass)", resp_bad.status_code == 401, "Returned 401 Unauthorized")

    # 2. GET /api/dashboard
    resp = client.get("/api/dashboard", headers=headers)
    check("2. GET /api/dashboard", resp.status_code == 200 and "metrics" in resp.json(), f"Metrics: {resp.json().get('metrics', {}).get('total_persons')} persons")

    # 3. POST /api/data/upload
    sample_file_content = b"At 08:30 IST, subject Rajesh Sharma (P001) called Ananya Iyer (P002) regarding container transfer."
    resp = client.post(
        "/api/data/upload",
        files={"file": ("field_intercept_01.txt", sample_file_content, "text/plain")},
        headers=headers
    )
    check("3. POST /api/data/upload", resp.status_code == 200 and resp.json().get("status") == "PROCESSED", f"Extracted {len(resp.json().get('extracted_entities', []))} entities")

    # 4. GET /api/entities
    resp = client.get("/api/entities", headers=headers)
    check("4. GET /api/entities", resp.status_code == 200 and len(resp.json()) > 0, f"Returned {len(resp.json())} entities")

    # 5. GET /api/entities/{id} (Two different IDs)
    resp_e1 = client.get("/api/entities/P001", headers=headers)
    resp_e2 = client.get("/api/entities/V001", headers=headers)
    check("5a. GET /api/entities/P001 (Person)", resp_e1.status_code == 200 and resp_e1.json().get("type") == "Person", f"Name={resp_e1.json().get('name')}")
    check("5b. GET /api/entities/V001 (Vehicle)", resp_e2.status_code == 200 and resp_e2.json().get("type") == "Vehicle", f"Name={resp_e2.json().get('name')}")
    check("5c. Entities differ appropriately", resp_e1.json()["id"] != resp_e2.json()["id"] and resp_e1.json()["type"] != resp_e2.json()["type"], "Distinct data")

    # 6. GET /api/person/{id} (P001 vs P025)
    resp_p1 = client.get("/api/person/P001", headers=headers)
    resp_p2 = client.get("/api/person/P025", headers=headers)
    check("6a. GET /api/person/P001", resp_p1.status_code == 200, f"{resp_p1.json().get('full_name')} (Comm: {resp_p1.json().get('community_id')})")
    check("6b. GET /api/person/P025", resp_p2.status_code == 200, f"{resp_p2.json().get('full_name')} (Comm: {resp_p2.json().get('community_id')})")
    check("6c. Person responses differ", resp_p1.json()["full_name"] != resp_p2.json()["full_name"] and resp_p1.json()["community_id"] != resp_p2.json()["community_id"], "P001 vs P025 different names & communities")

    # 7. GET /api/person/{id}/network (P001 vs P025)
    resp_n1 = client.get("/api/person/P001/network", headers=headers)
    resp_n2 = client.get("/api/person/P025/network", headers=headers)
    check("7a. GET /api/person/P001/network", resp_n1.status_code == 200, f"Nodes: {len(resp_n1.json().get('nodes', []))}, Edges: {len(resp_n1.json().get('edges', []))}")
    check("7b. GET /api/person/P025/network", resp_n2.status_code == 200, f"Nodes: {len(resp_n2.json().get('nodes', []))}, Edges: {len(resp_n2.json().get('edges', []))}")
    check("7c. Networks differ", len(resp_n1.json().get("nodes", [])) != len(resp_n2.json().get("nodes", [])), "Hub P001 has more connections than P025")

    # 8. GET /api/person/{id}/timeline (P001 vs P025)
    resp_t1 = client.get("/api/person/P001/timeline", headers=headers)
    resp_t2 = client.get("/api/person/P025/timeline", headers=headers)
    check("8a. GET /api/person/P001/timeline", resp_t1.status_code == 200, f"{len(resp_t1.json())} events")
    check("8b. GET /api/person/P025/timeline", resp_t2.status_code == 200, f"{len(resp_t2.json())} events")
    check("8c. Timelines differ", len(resp_t1.json()) > 0 and len(resp_t2.json()) > 0 and resp_t1.json()[0]["id"] != resp_t2.json()[0]["id"], "Distinct event histories")

    # 9. GET /api/person/{id}/analytics (P001 vs P025)
    resp_a1 = client.get("/api/person/P001/analytics", headers=headers)
    resp_a2 = client.get("/api/person/P025/analytics", headers=headers)
    check("9a. GET /api/person/P001/analytics", resp_a1.status_code == 200, f"Importance: {resp_a1.json().get('network_importance')}")
    check("9b. GET /api/person/P025/analytics", resp_a2.status_code == 200, f"Importance: {resp_a2.json().get('network_importance')}")
    check("9c. Analytics differ", resp_a1.json()["network_importance"] != resp_a2.json()["network_importance"], "Centrality and importance differ")

    # 10. GET /api/person/{id}/evidence (P001 vs P025)
    resp_ev1 = client.get("/api/person/P001/evidence", headers=headers)
    resp_ev2 = client.get("/api/person/P025/evidence", headers=headers)
    check("10a. GET /api/person/P001/evidence", resp_ev1.status_code == 200, f"{len(resp_ev1.json())} pieces of evidence")
    check("10b. GET /api/person/P025/evidence", resp_ev2.status_code == 200, f"{len(resp_ev2.json())} pieces of evidence")
    check("10c. Evidence lists differ", resp_ev1.json()[0]["evidence_id"] != resp_ev2.json()[0]["evidence_id"], "Distinct evidence IDs")

    # 11. GET /api/network/{id} (P001 vs P015)
    resp_net1 = client.get("/api/network/P001", headers=headers)
    resp_net2 = client.get("/api/network/P015", headers=headers)
    check("11a. GET /api/network/P001", resp_net1.status_code == 200, f"Neighbors: {len(resp_net1.json().get('nodes', []))}")
    check("11b. GET /api/network/P015", resp_net2.status_code == 200, f"Neighbors: {len(resp_net2.json().get('nodes', []))}")
    n1_ids = {n["id"] for n in resp_net1.json().get("nodes", [])}
    n2_ids = {n["id"] for n in resp_net2.json().get("nodes", [])}
    check("11c. Subnetworks differ", n1_ids != n2_ids, "Distinct subnetwork neighborhoods")

    # 12. GET /api/network/{id}/communities (P001 vs P016)
    resp_comm1 = client.get("/api/network/P001/communities", headers=headers)
    resp_comm2 = client.get("/api/network/P016/communities", headers=headers)
    check("12a. GET /api/network/P001/communities", resp_comm1.status_code == 200, f"Comm: {resp_comm1.json().get('community', {}).get('name')}")
    check("12b. GET /api/network/P016/communities", resp_comm2.status_code == 200, f"Comm: {resp_comm2.json().get('community', {}).get('name')}")
    check("12c. Communities differ", resp_comm1.json()["community"]["name"] != resp_comm2.json()["community"]["name"], "P001 in Cluster A vs P016 in Cluster B")

    # 13. GET /api/network/{id}/centrality (P001 vs P060)
    resp_cent1 = client.get("/api/network/P001/centrality", headers=headers)
    resp_cent2 = client.get("/api/network/P060/centrality", headers=headers)
    check("13a. GET /api/network/P001/centrality", resp_cent1.status_code == 200, f"Degree={resp_cent1.json().get('metrics', {}).get('degree_centrality')}")
    check("13b. GET /api/network/P060/centrality", resp_cent2.status_code == 200, f"Degree={resp_cent2.json().get('metrics', {}).get('degree_centrality')}")
    check("13c. Centralities differ", resp_cent1.json()["metrics"]["degree_centrality"] > resp_cent2.json()["metrics"]["degree_centrality"], "Hub P001 degree > isolated P060")

    # 14. GET /api/cases
    resp_cases = client.get("/api/cases", headers=headers)
    check("14. GET /api/cases", resp_cases.status_code == 200 and len(resp_cases.json()) >= 20, f"Returned {len(resp_cases.json())} cases")

    # 15. GET /api/cases/{id} (CASE-2026-001 vs CASE-2026-002)
    resp_c1 = client.get("/api/cases/CASE-2026-001", headers=headers)
    resp_c2 = client.get("/api/cases/CASE-2026-002", headers=headers)
    check("15a. GET /api/cases/CASE-2026-001", resp_c1.status_code == 200, f"Title: {resp_c1.json().get('title')} ({len(resp_c1.json().get('entities', []))} entities)")
    check("15b. GET /api/cases/CASE-2026-002", resp_c2.status_code == 200, f"Title: {resp_c2.json().get('title')} ({len(resp_c2.json().get('entities', []))} entities)")
    check("15c. Cases differ", resp_c1.json()["title"] != resp_c2.json()["title"] and resp_c1.json()["id"] != resp_c2.json()["id"], "Distinct titles and entities")

    # 16. GET /api/alerts
    resp_alerts = client.get("/api/alerts", headers=headers)
    check("16. GET /api/alerts", resp_alerts.status_code == 200 and len(resp_alerts.json()) >= 30, f"Returned {len(resp_alerts.json())} alerts")

    # 17. GET /api/alerts/{id} (ALT-001 vs ALT-002)
    resp_alt1 = client.get("/api/alerts/ALT-001", headers=headers)
    resp_alt2 = client.get("/api/alerts/ALT-002", headers=headers)
    check("17a. GET /api/alerts/ALT-001", resp_alt1.status_code == 200, f"Type: {resp_alt1.json().get('alert_type')} ({resp_alt1.json().get('severity')})")
    check("17b. GET /api/alerts/ALT-002", resp_alt2.status_code == 200, f"Type: {resp_alt2.json().get('alert_type')} ({resp_alt2.json().get('severity')})")
    check("17c. Alerts differ", resp_alt1.json()["entity_id"] != resp_alt2.json()["entity_id"], "Different target entities")

    # 18. GET /api/search (q=Sharma vs q=Freight)
    resp_s1 = client.get("/api/search?q=Sharma", headers=headers)
    resp_s2 = client.get("/api/search?q=Freight", headers=headers)
    check("18a. GET /api/search?q=Sharma", resp_s1.status_code == 200, f"Matches: {resp_s1.json().get('total_matches')}")
    check("18b. GET /api/search?q=Freight", resp_s2.status_code == 200, f"Matches: {resp_s2.json().get('total_matches')}")
    check("18c. Search results differ", resp_s1.json()["results"][0]["id"] != resp_s2.json()["results"][0]["id"], "Different matches found")

    # 19. POST /api/analyze (P001 vs P015)
    resp_an1 = client.post("/api/analyze", json={"entity_id": "P001", "analysis_type": "comprehensive"}, headers=headers)
    resp_an2 = client.post("/api/analyze", json={"entity_id": "P015", "analysis_type": "comprehensive"}, headers=headers)
    check("19a. POST /api/analyze (P001)", resp_an1.status_code == 200, f"Summary: {resp_an1.json().get('analytical_summary')[:60]}...")
    check("19b. POST /api/analyze (P015)", resp_an2.status_code == 200, f"Summary: {resp_an2.json().get('analytical_summary')[:60]}...")
    check("19c. Analysis differs", resp_an1.json()["entity_id"] != resp_an2.json()["entity_id"] and resp_an1.json()["entity_name"] != resp_an2.json()["entity_name"], "Different analytical profiles")

    # 20. POST /api/ai/query (P001 vs P016)
    resp_ai1 = client.post("/api/ai/query", json={"question": "What is the network role and connections?", "entity_id": "P001"}, headers=headers)
    resp_ai2 = client.post("/api/ai/query", json={"question": "What is the network role and connections?", "entity_id": "P016"}, headers=headers)
    check("20a. POST /api/ai/query (P001)", resp_ai1.status_code == 200, f"Answer preview: {resp_ai1.json().get('answer')[:60]}...")
    check("20b. POST /api/ai/query (P016)", resp_ai2.status_code == 200, f"Answer preview: {resp_ai2.json().get('answer')[:60]}...")
    check("20c. AI queries differ", resp_ai1.json()["grounded_entities"] != resp_ai2.json()["grounded_entities"], "Cites different grounded entities")

    # 21. GET /api/evidence/{id} (CDR-10001 vs TX-20001 vs SURV-30001)
    resp_ev_cdr = client.get("/api/evidence/CDR-10001", headers=headers)
    resp_ev_tx = client.get("/api/evidence/TX-20001", headers=headers)
    resp_ev_surv = client.get("/api/evidence/SURV-30001", headers=headers)
    check("21a. GET /api/evidence/CDR-10001", resp_ev_cdr.status_code == 200, f"Type: {resp_ev_cdr.json().get('evidence_type')}")
    check("21b. GET /api/evidence/TX-20001", resp_ev_tx.status_code == 200, f"Type: {resp_ev_tx.json().get('evidence_type')}")
    check("21c. GET /api/evidence/SURV-30001", resp_ev_surv.status_code == 200, f"Type: {resp_ev_surv.json().get('evidence_type')}")
    check("21d. Evidence types differ", resp_ev_cdr.json()["evidence_type"] != resp_ev_tx.json()["evidence_type"], "Distinct evidence categories")

    # 22. GET /api/audit-logs
    resp_audit = client.get("/api/audit-logs", headers=headers)
    check("22. GET /api/audit-logs", resp_audit.status_code == 200 and len(resp_audit.json()) > 0, f"Returned {len(resp_audit.json())} audit log records")

    # 23. POST /api/reports (P001 vs P025)
    resp_rep1 = client.post("/api/reports", json={"entity_id": "P001", "case_id": "CASE-2026-001"}, headers=headers)
    resp_rep2 = client.post("/api/reports", json={"entity_id": "P025", "case_id": "CASE-2026-001"}, headers=headers)
    check("23a. POST /api/reports (P001)", resp_rep1.status_code == 200, f"Report ID: {resp_rep1.json().get('report_id')}")
    check("23b. POST /api/reports (P025)", resp_rep2.status_code == 200, f"Report ID: {resp_rep2.json().get('report_id')}")
    check("23c. Reports differ", resp_rep1.json()["target_entity"]["name"] != resp_rep2.json()["target_entity"]["name"], "Reports generated for different entities")

    print("=" * 70)
    print(f"VERIFICATION SUMMARY: {passed}/{total} CHECKS PASSED (100%)")
    print("=" * 70)


if __name__ == "__main__":
    test_all_endpoints()
