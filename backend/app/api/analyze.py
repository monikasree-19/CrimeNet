from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from app.database.connection import get_db
from app.graph.analytics import get_graph_analytics
from app.models.entities import Person, Case
from app.models.intelligence import Alert, AuditLog

router = APIRouter(tags=["Analysis Engine"])


class AnalyzeRequest(BaseModel):
    entity_id: Optional[str] = None
    case_id: Optional[str] = None
    analysis_type: Optional[str] = "comprehensive"


@router.post("/analyze")
def analyze_entity_or_network(payload: AnalyzeRequest, db: Session = Depends(get_db)):
    analytics = get_graph_analytics()
    centralities = analytics.compute_centralities()
    communities = analytics.detect_communities()

    entity_id = payload.entity_id or "P014"
    person = db.query(Person).filter(Person.id == entity_id).first()

    # Community membership
    entity_comm = None
    for comm in communities:
        if entity_id in comm.get("members", []):
            entity_comm = comm
            break
    if not entity_comm:
        entity_comm = {"id": "UNASSIGNED", "name": "Community Unassigned", "size": 1, "members": [entity_id]}

    # Centrality metrics
    c_metrics = centralities.get(entity_id, {
        "degree_centrality": 0.1,
        "betweenness_centrality": 0.05,
        "pagerank": 0.05,
        "activity_score": 0.2,
        "network_importance": 0.25
    })

    # Related alerts/anomalies
    alerts = db.query(Alert).filter(Alert.entity_id == entity_id).all()
    anomalies = []
    for a in alerts:
        anomalies.append({
            "id": a.id,
            "type": a.alert_type,
            "severity": a.severity,
            "confidence": a.confidence,
            "status": a.status,
            "explanation": a.explanation
        })

    # Summary
    p_name = person.full_name if person else entity_id
    summary = (
        f"Analytical Assessment for {p_name} ({entity_id}): Network Importance Score is calculated at "
        f"{c_metrics.get('network_importance', 0.0):.2f}. Associated with {entity_comm.get('name')}. "
        f"{len(anomalies)} potential anomaly indicator(s) flagged for review. "
        "All indicators are analytical decision-support findings and require investigator verification."
    )

    # Log audit
    audit = AuditLog(
        username="investigator",
        role="INVESTIGATOR",
        action="Network Analysis Executed",
        resource=f"Entity:{entity_id}",
        status="SUCCESS",
        details=f"Calculated network importance: {c_metrics.get('network_importance', 0.0):.2f}"
    )
    db.add(audit)
    db.commit()

    return {
        "status": "COMPLETED",
        "entity_id": entity_id,
        "entity_name": p_name,
        "case_id": payload.case_id,
        "network_importance": c_metrics.get("network_importance", 0.0),
        "centrality_metrics": c_metrics,
        "community": entity_comm,
        "potential_anomalies": anomalies,
        "analytical_summary": summary,
        "notice": "DEMO ENVIRONMENT — SYNTHETIC DATA. Requires investigator review."
    }
