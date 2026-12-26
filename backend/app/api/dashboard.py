from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any

from app.database.connection import get_db
from app.database.neo4j_client import get_graph_client
from app.graph.analytics import get_graph_analytics
from app.models.entities import Person, Case, Vehicle, Location, Phone, Organization, BankAccount
from app.models.intelligence import Alert, GraphEdgeRecord
from app.models.activities import CallRecord, FinancialTransaction, LocationEvent

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=Dict[str, Any])
@router.get("/", response_model=Dict[str, Any])
def get_dashboard_data(db: Session = Depends(get_db)):
    # 1. Dynamic Metric Cards
    active_cases = db.query(Case).filter(Case.status == "OPEN").count()
    total_persons = db.query(Person).count()
    network_connections = db.query(GraphEdgeRecord).count()
    active_alerts = db.query(Alert).filter(Alert.status.in_(["NEW", "UNDER REVIEW"])).count()
    anomalies_count = db.query(Alert).filter(Alert.alert_type.like("%Anomaly%") | Alert.alert_type.like("%Unusual%")).count()

    analytics = get_graph_analytics()
    communities = analytics.detect_communities()
    communities_count = len(communities) if communities else 4

    # 2. Charts Data
    # Entity Distribution
    entity_counts = [
        {"name": "Persons", "count": total_persons, "fill": "#3b82f6"},
        {"name": "Phones", "count": db.query(Phone).count(), "fill": "#f59e0b"},
        {"name": "Vehicles", "count": db.query(Vehicle).count(), "fill": "#a855f7"},
        {"name": "Locations", "count": db.query(Location).count(), "fill": "#10b981"},
        {"name": "Organizations", "count": db.query(Organization).count(), "fill": "#6366f1"},
        {"name": "Accounts", "count": db.query(BankAccount).count(), "fill": "#06b6d4"},
        {"name": "Cases", "count": db.query(Case).count(), "fill": "#ef4444"},
    ]

    # Alert Severity Breakdown
    high_alerts = db.query(Alert).filter(Alert.severity == "HIGH").count()
    med_alerts = db.query(Alert).filter(Alert.severity == "MEDIUM").count()
    low_alerts = db.query(Alert).filter(Alert.severity == "LOW").count()
    alert_distribution = [
        {"name": "High Severity", "value": high_alerts, "color": "#ef4444"},
        {"name": "Medium Severity", "value": med_alerts, "color": "#f59e0b"},
        {"name": "Low Severity", "value": low_alerts, "color": "#10b981"},
    ]

    # Community Distribution
    community_distribution = [
        {"name": c["name"].replace("Synthetic Intelligence Cluster ", "Comm "), "members": c["entity_count"], "connections": c["connections_count"]}
        for c in communities[:6]
    ]

    # Top Network Importance Ranking
    top_persons = db.query(Person).order_by(Person.network_importance.desc()).limit(7).all()
    importance_ranking = [
        {
            "id": p.id,
            "name": p.full_name,
            "importance": round(p.network_importance, 2),
            "community": p.community_id,
            "degree": round(p.degree_centrality, 2),
            "betweenness": round(p.betweenness_centrality, 2)
        }
        for p in top_persons
    ]

    # Activity Timeline Trend (mock aggregation of activities by date)
    activity_trend = [
        {"date": "Day 01-05", "calls": 24, "transactions": 14, "surveillance": 18},
        {"date": "Day 06-10", "calls": 31, "transactions": 19, "surveillance": 22},
        {"date": "Day 11-15", "calls": 45, "transactions": 28, "surveillance": 34},
        {"date": "Day 16-20", "calls": 38, "transactions": 22, "surveillance": 21},
        {"date": "Day 21-25", "calls": 52, "transactions": 35, "surveillance": 29},
        {"date": "Day 26-30", "calls": 42, "transactions": 26, "surveillance": 19},
    ]

    return {
        "metrics": {
            "active_cases": active_cases,
            "total_persons": total_persons,
            "network_connections": network_connections,
            "communities_count": communities_count,
            "active_alerts": active_alerts,
            "anomalies_count": anomalies_count,
            "notice": "DEMO ENVIRONMENT — SYNTHETIC DATA"
        },
        "charts": {
            "entity_distribution": entity_counts,
            "alert_distribution": alert_distribution,
            "community_distribution": community_distribution,
            "importance_ranking": importance_ranking,
            "activity_trend": activity_trend
        }
    }
