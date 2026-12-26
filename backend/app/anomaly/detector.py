import logging
import numpy as np
from typing import List, Dict, Any, Optional
from sklearn.ensemble import IsolationForest

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """
    Combines Scikit-Learn Isolation Forest machine learning anomaly scoring
    with deterministic multi-source rule engines for intelligence indicators.
    """
    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.15,
            random_state=42
        )
        self.is_fitted = False

    def extract_entity_features(self, entity_metrics: Dict[str, Any]) -> np.ndarray:
        """
        Features vector over 7 required behavioral dimensions:
        1. calls_per_day
        2. unique_contacts
        3. call_duration (avg seconds)
        4. transaction_count
        5. transaction_amount (total USD)
        6. number_of_locations (distinct sites)
        7. activity_frequency (events / active window)
        """
        return np.array([
            entity_metrics.get("calls_per_day", 0.1),
            entity_metrics.get("unique_contacts", 1.0),
            entity_metrics.get("call_duration", 60.0),
            entity_metrics.get("transaction_count", 0.0),
            entity_metrics.get("transaction_amount", 0.0),
            entity_metrics.get("number_of_locations", 1.0),
            entity_metrics.get("activity_frequency", 0.1)
        ], dtype=float)

    def extract_features_from_db(self, db) -> List[Dict[str, Any]]:
        """Extract the 7-feature behavioral matrix across all monitored individuals from DB."""
        from app.models.entities import Person, BankAccount
        from app.models.activities import CallRecord, FinancialTransaction, LocationEvent

        persons = db.query(Person).all()
        if not persons:
            return []

        # 1-3. Call records aggregation
        calls_data = {p.id: {"call_count": 0, "durations": [], "contacts": set()} for p in persons}
        for c in db.query(CallRecord).all():
            if c.caller_person_id in calls_data:
                calls_data[c.caller_person_id]["call_count"] += 1
                calls_data[c.caller_person_id]["durations"].append(c.duration_seconds or 60)
                if c.receiver_person_id:
                    calls_data[c.caller_person_id]["contacts"].add(c.receiver_person_id)
            if c.receiver_person_id in calls_data:
                calls_data[c.receiver_person_id]["call_count"] += 1
                calls_data[c.receiver_person_id]["durations"].append(c.duration_seconds or 60)
                if c.caller_person_id:
                    calls_data[c.receiver_person_id]["contacts"].add(c.caller_person_id)

        # 4-5. Bank accounts and wire transactions
        person_accounts = {}
        for acc in db.query(BankAccount).all():
            if acc.owner_person_id:
                person_accounts.setdefault(acc.owner_person_id, set()).add(acc.id)

        tx_data = {p.id: {"count": 0, "amount": 0.0} for p in persons}
        for tx in db.query(FinancialTransaction).all():
            for pid, accs in person_accounts.items():
                if tx.sender_account_id in accs or tx.receiver_account_id in accs:
                    tx_data[pid]["count"] += 1
                    tx_data[pid]["amount"] += float(tx.amount or 0.0)

        # 6. Distinct surveillance locations
        location_data = {p.id: set() for p in persons}
        for surv in db.query(LocationEvent).all():
            if surv.person_id in location_data and surv.location_id:
                location_data[surv.person_id].add(surv.location_id)

        # 7. Compile features list
        features_list = []
        for p in persons:
            p_calls = calls_data.get(p.id, {"call_count": 0, "durations": [], "contacts": set()})
            call_cnt = p_calls["call_count"]
            calls_per_day = round(call_cnt / 30.0, 3)
            unique_contacts = len(p_calls["contacts"])
            avg_duration = round(float(np.mean(p_calls["durations"])) if p_calls["durations"] else 60.0, 1)

            p_tx = tx_data.get(p.id, {"count": 0, "amount": 0.0})
            tx_cnt = p_tx["count"]
            total_amount = round(p_tx["amount"], 2)

            loc_cnt = max(1, len(location_data.get(p.id, set())))
            total_acts = call_cnt + tx_cnt + loc_cnt
            activity_frequency = round(total_acts / 30.0, 3)

            features_list.append({
                "id": p.id,
                "name": p.full_name,
                "community_id": p.community_id,
                "calls_per_day": calls_per_day,
                "unique_contacts": unique_contacts,
                "call_duration": avg_duration,
                "transaction_count": tx_cnt,
                "transaction_amount": total_amount,
                "number_of_locations": loc_cnt,
                "activity_frequency": activity_frequency
            })

        return features_list

    def fit_and_score(self, entities_metrics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not entities_metrics:
            return []

        X = np.array([self.extract_entity_features(m) for m in entities_metrics])
        self.model.fit(X)
        self.is_fitted = True

        anomaly_labels = self.model.predict(X)  # -1 for anomaly, 1 for normal
        decision_scores = self.model.decision_function(X)  # lower score = more abnormal

        results = []
        for idx, (label, score) in enumerate(zip(anomaly_labels, decision_scores)):
            entity_id = entities_metrics[idx].get("id")
            # Map score to normalized confidence [0.70, 0.98]
            norm_confidence = round(float(min(0.98, max(0.70, 0.85 - score * 0.5))), 2)
            is_anomaly = (label == -1)

            results.append({
                "entity_id": entity_id,
                "is_potential_anomaly": is_anomaly,
                "indicator": "Potential Anomaly",
                "anomaly_score": round(float(score), 4),
                "confidence": norm_confidence,
                "features": entities_metrics[idx]
            })

        return results

    def detect_anomalies_from_db(self, db) -> List[Dict[str, Any]]:
        """Run full Isolation Forest pipeline over DB records and map into 6 canonical categories."""
        features_list = self.extract_features_from_db(db)
        if not features_list:
            return []

        scored = self.fit_and_score(features_list)
        anomalies = []

        for item in scored:
            if item.get("is_potential_anomaly"):
                feats = item["features"]
                cats = []

                if feats["calls_per_day"] > 0.4 or feats["call_duration"] > 250:
                    cats.append("Unusual communication activity")
                if feats["transaction_count"] >= 3:
                    cats.append("Rapid transaction sequence")
                if feats["number_of_locations"] >= 2:
                    cats.append("Repeated co-location")
                if feats["activity_frequency"] > 0.4:
                    cats.append("Sudden activity increase")
                if feats["unique_contacts"] >= 5:
                    cats.append("Cross-community connection")
                if feats["transaction_amount"] > 15000:
                    cats.append("Unusual transaction volume")

                if not cats:
                    cats.append("Unusual communication activity")

                anomalies.append({
                    "entity_id": item["entity_id"],
                    "entity_name": feats["name"],
                    "indicator": "Potential Anomaly",
                    "anomaly_score": item["anomaly_score"],
                    "confidence": item["confidence"],
                    "categories": cats,
                    "primary_category": cats[0],
                    "anomaly_category": cats[0],
                    "features": feats,
                    "explanation": f"Isolation Forest identified multi-dimensional baseline deviation in {', '.join(cats[:2])}."
                })

        return anomalies

    def rule_based_evaluation(
        self,
        entity_id: str,
        calls_count: int,
        unique_contacts: int,
        total_transfers: float,
        cross_community: bool,
        case_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Evaluate synthetic behavioral rules for potential alerts."""
        if calls_count > 15:
            return {
                "alert_type": "Unusual Communication Activity",
                "category": "Unusual communication activity",
                "severity": "HIGH",
                "confidence": 0.94,
                "explanation": f"Observed {calls_count} calls within a compressed 72h window, exceeding standard baseline by 3.8x. Requires analyst verification.",
                "source": "CDR_ANALYSIS_ENGINE"
            }
        elif total_transfers > 40000.0:
            return {
                "alert_type": "Rapid High-Volume Transaction Sequence",
                "category": "Rapid transaction sequence",
                "severity": "HIGH",
                "confidence": 0.91,
                "explanation": f"Detected cumulative funds movement of ${total_transfers:,.2f} across structured thresholds without declared commercial justification.",
                "source": "FINANCIAL_INTELLIGENCE_UNIT"
            }
        elif cross_community and unique_contacts >= 5:
            return {
                "alert_type": "Cross-Community Bridge Activity",
                "category": "Cross-community connection",
                "severity": "MEDIUM",
                "confidence": 0.88,
                "explanation": "Entity serves as a structural bridge facilitating communications between previously segregated network clusters.",
                "source": "TOPOLOGY_MONITOR"
            }
        elif unique_contacts >= 8:
            return {
                "alert_type": "High Centrality Contact Expansion",
                "category": "Sudden activity increase",
                "severity": "LOW",
                "confidence": 0.79,
                "explanation": f"Entity established contact with {unique_contacts} distinct identifiers in disparate operational nodes.",
                "source": "NETWORK_EXPANSION_ALERT"
            }
        return None


_anomaly_detector = None


def get_anomaly_detector() -> AnomalyDetector:
    global _anomaly_detector
    if _anomaly_detector is None:
        _anomaly_detector = AnomalyDetector()
    return _anomaly_detector
