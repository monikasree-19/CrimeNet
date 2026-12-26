import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.graph.analytics import get_graph_analytics
from app.anomaly.detector import get_anomaly_detector


def test_centrality_and_network_importance():
    analytics = get_graph_analytics()
    centralities = analytics.compute_centralities()
    assert len(centralities) > 0

    # Key node P014 should have high importance
    p014_metrics = centralities.get("P014")
    assert p014_metrics is not None
    assert p014_metrics["network_importance"] > 0.20
    assert p014_metrics["betweenness_centrality"] >= 0.0


def test_community_detection():
    analytics = get_graph_analytics()
    comms = analytics.detect_communities()
    assert len(comms) >= 2

    # Ensure members in each community are valid
    for c in comms:
        assert len(c["members"]) > 0


def test_anomaly_detection_isolation_forest():
    detector = get_anomaly_detector()
    sample_entities = [
        {"id": f"P{i:03d}", "calls_per_day": 1.5, "unique_contacts": 3, "avg_call_duration": 120, "tx_count": 2, "total_tx_amount": 1000, "location_count": 2, "activity_frequency": 0.2}
        for i in range(1, 40)
    ]
    # Injected outlier
    sample_entities.append({
        "id": "P099",
        "calls_per_day": 45.0,
        "unique_contacts": 28,
        "avg_call_duration": 850,
        "tx_count": 42,
        "total_tx_amount": 95000,
        "location_count": 14,
        "activity_frequency": 0.95
    })

    results = detector.fit_and_score(sample_entities)
    assert len(results) == len(sample_entities)
    outlier_res = next(r for r in results if r["entity_id"] == "P099")
    assert bool(outlier_res["is_potential_anomaly"]) is True
    assert outlier_res["confidence"] > 0.70
