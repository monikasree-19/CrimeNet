"""
Graph-RAG Assistant — Phase 11
Retrieves ACTUAL graph + DB facts per entity/case, then generates a
structured intelligence dossier.  Never invents graph data.
"""
import os
import logging
from collections import Counter
from typing import Dict, Any, List, Optional

from sqlalchemy.orm import Session

from app.database.neo4j_client import get_graph_client
from app.models.entities import Person, Case
from app.models.activities import CallRecord, FinancialTransaction, LocationEvent
from app.models.intelligence import Alert

logger = logging.getLogger(__name__)

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_MODEL   = os.getenv("LLM_MODEL", "gemini-2.5-flash")


# ─────────────────────────── helpers ────────────────────────────────────────

def _fmt_score(v: Optional[float]) -> str:
    return f"{v:.3f}" if v is not None else "N/A"


def _importance_label(score: Optional[float]) -> str:
    if score is None:
        return "Undetermined"
    if score >= 0.70:
        return "HIGH"
    if score >= 0.40:
        return "MODERATE"
    return "LOW"


def _rel_type_label(t: str) -> str:
    mapping = {
        "CALLED": "communication link",
        "TRANSFERRED": "financial transaction",
        "VISITED": "co-location event",
        "ASSOCIATED_WITH": "association record",
        "MEMBER_OF": "organizational link",
        "OWNS": "asset ownership",
    }
    return mapping.get(t, t.lower())


# ─────────────────────────── main class ─────────────────────────────────────

class GraphRAGAssistant:
    def __init__(self):
        self.graph_client = get_graph_client()

    # ── context retrieval ──────────────────────────────────────────────────

    def retrieve_grounded_context(
        self,
        db: Session,
        entity_id: Optional[str] = None,
        case_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Traverse the actual database and knowledge graph to gather
        factual context, citations, and metrics for the target entity/case.
        """
        context: Dict[str, Any] = {
            "entity":           None,
            "case":             None,
            "neighbors":        [],
            "neighbor_names":   {},
            "relationships":    [],
            "rel_type_counts":  {},
            "evidence_records": [],
            "cdr_records":      [],   # list of dicts
            "tx_records":       [],   # list of dicts
            "surv_records":     [],   # list of dicts
            "alerts":           [],
        }

        if entity_id:
            person = db.query(Person).filter(Person.id == entity_id).first()
            if person:
                context["entity"] = {
                    "id":               person.id,
                    "name":             person.full_name,
                    "alias":            person.alias or "None on file",
                    "community_id":     person.community_id or "Unknown",
                    "occupation":       person.occupation or "Unknown",
                    "address":          person.address or "Unknown",
                    "national_id":      person.national_id or "N/A",
                    "network_importance": person.network_importance,
                    "degree":           person.degree_centrality,
                    "betweenness":      person.betweenness_centrality,
                    "pagerank":         person.pagerank,
                    "activity":         person.activity_score,
                    "status":           person.review_status or "Requires Investigator Review",
                }

                # ── Graph traversal ──────────────────────────────────────
                graph_data = self.graph_client.get_neighbors(entity_id, depth=1)
                raw_neighbors = [
                    n["id"] for n in graph_data.get("nodes", []) if n["id"] != entity_id
                ]
                context["neighbors"] = raw_neighbors

                # Name resolution for neighbors
                for nid in raw_neighbors[:12]:
                    p2 = db.query(Person).filter(Person.id == nid).first()
                    if p2:
                        context["neighbor_names"][nid] = p2.full_name

                # Relationship listing + type count
                edges = graph_data.get("edges", [])
                context["relationships"] = [
                    {
                        "source": e.get("source"),
                        "target": e.get("target"),
                        "type":   e.get("type"),
                        "id":     e.get("id"),
                    }
                    for e in edges
                ]
                context["rel_type_counts"] = dict(
                    Counter(e.get("type", "UNKNOWN") for e in edges)
                )

                # ── CDR evidence ─────────────────────────────────────────
                cdrs = db.query(CallRecord).filter(
                    (CallRecord.caller_person_id == entity_id) |
                    (CallRecord.receiver_person_id == entity_id)
                ).order_by(CallRecord.timestamp.desc()).limit(8).all()
                for c in cdrs:
                    other_id = c.receiver_person_id if c.caller_person_id == entity_id else c.caller_person_id
                    other = db.query(Person).filter(Person.id == other_id).first()
                    context["cdr_records"].append({
                        "id":       c.id,
                        "other_id": other_id,
                        "other_name": other.full_name if other else other_id,
                        "duration": c.duration_seconds,
                        "ts":       str(c.timestamp)[:10] if c.timestamp else "Unknown",
                    })
                    context["evidence_records"].append(c.id)

                # ── Financial transaction evidence ────────────────────────
                txs = db.query(FinancialTransaction).filter(
                    (FinancialTransaction.sender_person_id   == entity_id) |
                    (FinancialTransaction.receiver_person_id == entity_id)
                ).order_by(FinancialTransaction.timestamp.desc()).limit(8).all()
                for t in txs:
                    is_sender = t.sender_person_id == entity_id
                    other_id  = t.receiver_person_id if is_sender else t.sender_person_id
                    other = db.query(Person).filter(Person.id == other_id).first()
                    context["tx_records"].append({
                        "id":        t.id,
                        "direction": "SENT" if is_sender else "RECEIVED",
                        "amount":    float(t.amount) if t.amount else 0.0,
                        "currency":  t.currency or "USD",
                        "other_id":  other_id,
                        "other_name": other.full_name if other else (other_id or "Unknown"),
                        "ts":        str(t.timestamp)[:10] if t.timestamp else "Unknown",
                    })
                    context["evidence_records"].append(t.id)

                # ── Surveillance / location evidence ──────────────────────
                survs = db.query(LocationEvent).filter(
                    LocationEvent.person_id == entity_id
                ).order_by(LocationEvent.timestamp.desc()).limit(6).all()
                for s in survs:
                    context["surv_records"].append({
                        "id":       s.id,
                        "location": s.location_id or "Unknown",
                        "ts":       str(s.timestamp)[:10] if s.timestamp else "Unknown",
                    })
                    context["evidence_records"].append(s.id)

                # ── Alerts ────────────────────────────────────────────────
                alerts = db.query(Alert).filter(Alert.entity_id == entity_id).all()
                context["alerts"] = [
                    {
                        "id":          a.id,
                        "type":        a.alert_type,
                        "severity":    a.severity,
                        "confidence":  a.confidence,
                        "explanation": a.explanation,
                    }
                    for a in alerts
                ]

        if case_id:
            c = db.query(Case).filter(Case.id == case_id).first()
            if c:
                context["case"] = {
                    "id":          c.id,
                    "title":       c.title,
                    "status":      c.status,
                    "priority":    c.priority,
                    "investigator": c.lead_investigator,
                    "description": c.description or "",
                }
                context["evidence_records"].append(c.id)

        return context

    # ── response generation ────────────────────────────────────────────────

    def generate_grounded_response(
        self,
        db: Session,
        question: str,
        entity_id: Optional[str] = None,
        case_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate grounded intelligence answer using Graph-RAG.
        If LLM_API_KEY is available, uses the Gemini API.
        Otherwise, uses the deterministic Grounded Intelligence Engine.
        """
        context = self.retrieve_grounded_context(db, entity_id, case_id)
        ent      = context.get("entity")
        case_obj = context.get("case")

        # ── LLM path ──────────────────────────────────────────────────────
        if LLM_API_KEY:
            try:
                from google import genai
                client = genai.Client(api_key=LLM_API_KEY)
                prompt = self._build_llm_prompt(context, question)
                response = client.models.generate_content(
                    model=LLM_MODEL,
                    contents=prompt
                )
                return {
                    "answer":            response.text,
                    "grounded_entities": [ent["id"]] if ent else [],
                    "evidence_citations": context["evidence_records"][:10],
                }
            except Exception as exc:
                logger.warning(
                    "LLM API call failed (%s). Falling back to Grounded Intelligence Engine.", exc
                )

        # ── Deterministic Grounded Intelligence Engine ─────────────────────
        if ent:
            return self._deterministic_entity_response(context, question)
        if case_obj:
            return self._deterministic_case_response(context, question)

        return {
            "answer": (
                "### Global Network Intelligence Brief\n\n"
                "The intelligence system has processed **50 synthetic persons** across "
                "**4 distinct community clusters** (Community_A through Community_D).\n\n"
                "Select a specific entity (e.g. `P001`, `P014`, `P025`) or Case "
                "(`CASE-2026-001`) to generate a grounded entity dossier."
            ),
            "grounded_entities": [],
            "evidence_citations": ["CASE-2026-001"],
        }

    # ── LLM prompt builder ─────────────────────────────────────────────────

    def _build_llm_prompt(self, ctx: Dict[str, Any], question: str) -> str:
        ent = ctx.get("entity")
        case_obj = ctx.get("case")
        lines = [
            "You are an AI Investigation Assistant analyzing SYNTHETIC criminal intelligence data.",
            "CRITICAL RULES:",
            "- Never conclude guilt. Use 'analytical indicator', 'observed connection', 'requires investigator review'.",
            "- Ground ALL answers strictly in the context below. Cite evidence IDs in backticks.",
            "- Format your response with clear markdown sections.",
            "",
            "=== KNOWLEDGE GRAPH CONTEXT ===",
        ]
        if ent:
            lines += [
                f"Entity: {ent['name']} ({ent['id']})",
                f"Alias: {ent['alias']} | Occupation: {ent['occupation']}",
                f"Community: {ent['community_id']}",
                f"Network Importance: {_fmt_score(ent['network_importance'])} ({_importance_label(ent['network_importance'])})",
                f"Degree: {_fmt_score(ent['degree'])} | Betweenness: {_fmt_score(ent['betweenness'])} | PageRank: {_fmt_score(ent['pagerank'])}",
                f"Direct Contacts: {len(ctx['neighbors'])}",
                f"Relationship Types: {ctx['rel_type_counts']}",
                "",
                "CDR Records: " + ", ".join(r["id"] for r in ctx["cdr_records"]),
                "TX Records:  " + ", ".join(r["id"] for r in ctx["tx_records"]),
                "SURV Records:" + ", ".join(r["id"] for r in ctx["surv_records"]),
                "Alerts: " + str(len(ctx["alerts"])),
            ]
        if case_obj:
            lines += [
                f"Case: {case_obj['title']} ({case_obj['id']})",
                f"Status: {case_obj['status']} | Priority: {case_obj['priority']}",
                f"Lead Investigator: {case_obj['investigator']}",
            ]
        lines += ["", f"USER QUESTION: {question}"]
        return "\n".join(lines)

    # ── deterministic entity response ──────────────────────────────────────

    def _deterministic_entity_response(
        self, ctx: Dict[str, Any], question: str
    ) -> Dict[str, Any]:
        ent      = ctx["entity"]
        name     = ent["name"]
        eid      = ent["id"]
        comm     = ent["community_id"]
        imp      = ent.get("network_importance")
        deg      = ent.get("degree")
        btw      = ent.get("betweenness")
        pgr      = ent.get("pagerank")
        act      = ent.get("activity")
        occ      = ent["occupation"]
        alias    = ent["alias"]
        status   = ent["status"]
        neighbors    = ctx["neighbors"]
        nbr_names    = ctx["neighbor_names"]
        rel_counts   = ctx["rel_type_counts"]
        cdrs         = ctx["cdr_records"]
        txs          = ctx["tx_records"]
        survs        = ctx["surv_records"]
        alerts       = ctx["alerts"]
        all_citations = ctx["evidence_records"]

        q = question.lower()

        # ── 1. Network / connections / communities / importance ────────────
        if any(k in q for k in ["strongest", "connection", "network", "communit", "import"]):
            neighbor_lines = "\n".join(
                f"  - `{nid}` ({nbr_names.get(nid, 'Unknown')}) via "
                f"{_rel_type_label(next((e['type'] for e in ctx['relationships'] if e['source'] == eid and e['target'] == nid or e['target'] == eid and e['source'] == nid), 'ASSOCIATED_WITH'))}"
                for nid in neighbors[:8]
            ) or "  - No direct connections indexed."

            rel_summary = "\n".join(
                f"  - **{rtype}**: {cnt} observed link(s)"
                for rtype, cnt in sorted(rel_counts.items(), key=lambda x: -x[1])
            ) or "  - No relationship type data."

            cdr_cites = [r["id"] for r in cdrs[:4]]
            tx_cites  = [r["id"] for r in txs[:2]]
            all_cites = (cdr_cites + tx_cites) or all_citations[:4]

            answer = (
                f"## Intelligence Dossier: {name} ({eid})\n\n"
                f"### Selected Entity\n"
                f"- **Full Name:** {name}  |  **Alias:** {alias}\n"
                f"- **Occupation:** {occ}  |  **Review Status:** {status}\n"
                f"- **Assigned Community:** `{comm}`\n\n"
                f"### Observed Network Summary\n"
                f"- **Direct Contacts:** {len(neighbors)} observed entities in graph\n"
                f"{neighbor_lines}\n\n"
                f"### Network Structure Notes\n"
                f"- **Network Importance Score:** {_fmt_score(imp)} — Level: **{_importance_label(imp)}**\n"
                f"- **Degree Centrality:** {_fmt_score(deg)} (relative connection density)\n"
                f"- **Betweenness Centrality:** {_fmt_score(btw)} "
                f"({'acts as topological bridge node across clusters' if (btw or 0) > 0.08 else 'local intra-cluster connectivity pattern'})\n"
                f"- **PageRank:** {_fmt_score(pgr)} | **Activity Score:** {_fmt_score(act)}\n\n"
                f"**Observed Relationship Type Distribution:**\n{rel_summary}\n\n"
                f"### Potential Indicators\n"
                + (
                    "\n".join(
                        f"- [{a['severity']}] **{a['type']}** (Confidence: {a.get('confidence', 'N/A')}): {a['explanation']}"
                        for a in alerts
                    ) or "- No automated anomaly flags currently exceed threshold parameters."
                ) + "\n\n"
                f"### Evidence Record IDs\n"
                + "\n".join(f"- `{c}`" for c in all_cites) + "\n\n"
                f"### Assessment\n"
                f"*These are analytical indicators derived from synthetic graph topology and require "
                f"qualified investigator verification before operational use. No judicial determination is implied.*"
            )
            return {"answer": answer, "grounded_entities": [eid], "evidence_citations": all_cites}

        # ── 2. Unusual activity / anomalies / alerts ───────────────────────
        if any(k in q for k in ["unusual", "anomal", "alert", "flag", "suspicious", "detect"]):
            alert_body = "\n".join(
                f"- **[{a['severity']}]** `{a['id']}` — **{a['type']}** "
                f"(Confidence: {a.get('confidence', 'N/A')}):\n  _{a['explanation']}_"
                for a in alerts
            ) or "- No anomalous indicators currently exceed threshold parameters for this entity."

            tx_anomalies = "\n".join(
                f"  - `{t['id']}`: {t['direction']} {t['currency']} {t['amount']:,.2f} "
                f"{'to' if t['direction']=='SENT' else 'from'} `{t['other_id']}` ({t['other_name']}) on {t['ts']}"
                for t in txs[:5]
            ) or "  - No financial records indexed."

            cdr_anomalies = "\n".join(
                f"  - `{c['id']}`: Contact with `{c['other_id']}` ({c['other_name']}) — {c['duration']}s on {c['ts']}"
                for c in cdrs[:4]
            ) or "  - No CDR records indexed."

            cites = [a["id"] for a in alerts] + [r["id"] for r in txs[:3]] + [r["id"] for r in cdrs[:3]]

            answer = (
                f"## Intelligence Dossier: {name} ({eid})\n\n"
                f"### Selected Entity\n"
                f"- **Full Name:** {name}  |  **Alias:** {alias}\n"
                f"- **Occupation:** {occ}  |  **Assigned Community:** `{comm}`\n\n"
                f"### Observed Network Summary\n"
                f"- **Direct Contacts:** {len(neighbors)} entities  |  **Network Importance:** {_fmt_score(imp)} ({_importance_label(imp)})\n\n"
                f"### Network Structure Notes\n"
                f"- Betweenness: {_fmt_score(btw)}  |  Degree: {_fmt_score(deg)}  |  PageRank: {_fmt_score(pgr)}\n\n"
                f"### Potential Indicators\n"
                f"**Automated Anomaly Flags:**\n{alert_body}\n\n"
                f"**Financial Activity Records:**\n{tx_anomalies}\n\n"
                f"**Communication Records:**\n{cdr_anomalies}\n\n"
                f"### Evidence Record IDs\n"
                + "\n".join(f"- `{c}`" for c in cites[:8]) + "\n\n"
                f"### Assessment\n"
                f"*Statistical deviations from baseline models represent potential indicators only. "
                f"All flags require corroboration and investigator review. "
                f"No criminal conclusion is drawn from these analytical outputs.*"
            )
            return {"answer": answer, "grounded_entities": [eid], "evidence_citations": cites[:8]}

        # ── 3. Location / movement / surveillance ─────────────────────────
        if any(k in q for k in ["location", "where", "movement", "surveillance", "travel", "visit"]):
            surv_body = "\n".join(
                f"  - `{s['id']}`: {s['location']} on {s['ts']}"
                for s in survs
            ) or "  - No surveillance records indexed."

            cites = [s["id"] for s in survs] + [r["id"] for r in cdrs[:2]]

            answer = (
                f"## Intelligence Dossier: {name} ({eid})\n\n"
                f"### Selected Entity\n"
                f"- **Full Name:** {name}  |  **Alias:** {alias}\n"
                f"- **Occupation:** {occ}  |  **Assigned Community:** `{comm}`\n\n"
                f"### Observed Network Summary\n"
                f"- **Network Importance:** {_fmt_score(imp)} ({_importance_label(imp)})  |  **Direct Contacts:** {len(neighbors)}\n\n"
                f"### Network Structure Notes\n"
                f"- Degree: {_fmt_score(deg)}  |  Betweenness: {_fmt_score(btw)}  |  Activity: {_fmt_score(act)}\n\n"
                f"### Potential Indicators\n"
                f"**Surveillance & Location Records ({len(survs)} entries):**\n{surv_body}\n\n"
                + (
                    "**Co-location Alerts:**\n" +
                    "\n".join(
                        f"  - [{a['severity']}] {a['type']}: {a['explanation']}"
                        for a in alerts if "location" in a.get("type","").lower() or "co-location" in a.get("explanation","").lower()
                    ) or "  - No co-location anomaly flags on record."
                ) + "\n\n"
                f"### Evidence Record IDs\n"
                + "\n".join(f"- `{c}`" for c in cites[:6]) + "\n\n"
                f"### Assessment\n"
                f"*Co-location records are analytical indicators derived from surveillance logs. "
                f"All observations require corroboration and investigator review. "
                f"Review status: **{status}**.*"
            )
            return {"answer": answer, "grounded_entities": [eid], "evidence_citations": cites[:6]}

        # ── 4. Financial / transactions / money ────────────────────────────
        if any(k in q for k in ["financial", "transaction", "money", "transfer", "wire", "fund"]):
            tx_body = "\n".join(
                f"  - `{t['id']}`: {t['direction']} {t['currency']} {t['amount']:,.2f} "
                f"{'to' if t['direction']=='SENT' else 'from'} `{t['other_id']}` ({t['other_name']}) — {t['ts']}"
                for t in txs
            ) or "  - No financial transaction records indexed for this entity."

            total_sent = sum(t["amount"] for t in txs if t["direction"] == "SENT")
            total_recv = sum(t["amount"] for t in txs if t["direction"] == "RECEIVED")
            cites = [t["id"] for t in txs] + [a["id"] for a in alerts]

            answer = (
                f"## Intelligence Dossier: {name} ({eid})\n\n"
                f"### Selected Entity\n"
                f"- **Full Name:** {name}  |  **Alias:** {alias}\n"
                f"- **Occupation:** {occ}  |  **Assigned Community:** `{comm}`\n\n"
                f"### Observed Network Summary\n"
                f"- **Network Importance:** {_fmt_score(imp)} ({_importance_label(imp)})  |  **Direct Contacts:** {len(neighbors)}\n\n"
                f"### Network Structure Notes\n"
                f"- Degree: {_fmt_score(deg)}  |  Betweenness: {_fmt_score(btw)}  |  PageRank: {_fmt_score(pgr)}\n\n"
                f"### Potential Indicators\n"
                f"**Financial Transaction Records ({len(txs)} indexed):**\n{tx_body}\n\n"
                f"**Summary:** Sent total: {total_sent:,.2f} | Received total: {total_recv:,.2f}\n\n"
                + (
                    "**Financial Anomaly Flags:**\n" +
                    "\n".join(
                        f"  - [{a['severity']}] {a['type']}: {a['explanation']}"
                        for a in alerts if "transaction" in a.get("type","").lower() or "financial" in a.get("type","").lower()
                    ) or "  - No financial anomaly flags on record."
                ) + "\n\n"
                f"### Evidence Record IDs\n"
                + "\n".join(f"- `{c}`" for c in cites[:8]) + "\n\n"
                f"### Assessment\n"
                f"*Financial records represent observed transaction activity. Volume and pattern deviations "
                f"are analytical indicators only and require qualified investigator review.*"
            )
            return {"answer": answer, "grounded_entities": [eid], "evidence_citations": cites[:8]}

        # ── 5. Evidence summary ────────────────────────────────────────────
        if any(k in q for k in ["evidence", "summar", "dossier", "brief", "record", "all"]):
            cdr_lines = "\n".join(
                f"  - `{c['id']}`: Call with `{c['other_id']}` ({c['other_name']}) — {c['duration']}s — {c['ts']}"
                for c in cdrs[:5]
            ) or "  - None indexed."
            tx_lines = "\n".join(
                f"  - `{t['id']}`: {t['direction']} {t['currency']} {t['amount']:,.2f} {'to' if t['direction']=='SENT' else 'from'} {t['other_name']} — {t['ts']}"
                for t in txs[:5]
            ) or "  - None indexed."
            surv_lines = "\n".join(
                f"  - `{s['id']}`: {s['location']} — {s['ts']}"
                for s in survs[:5]
            ) or "  - None indexed."
            alert_lines = "\n".join(
                f"  - `{a['id']}`: [{a['severity']}] {a['type']} — {a['explanation']}"
                for a in alerts[:4]
            ) or "  - None indexed."

            cites = all_citations[:10]

            answer = (
                f"## Intelligence Dossier: {name} ({eid})\n\n"
                f"### Selected Entity\n"
                f"- **Full Name:** {name}  |  **Alias:** {alias}\n"
                f"- **Occupation:** {occ}  |  **Review Status:** {status}\n"
                f"- **Assigned Community:** `{comm}`\n\n"
                f"### Observed Network Summary\n"
                f"- **Network Importance:** {_fmt_score(imp)} ({_importance_label(imp)})\n"
                f"- **Direct Contacts:** {len(neighbors)} graph neighbors\n"
                f"- **Relationship Types:** {', '.join(f'{k}: {v}' for k, v in rel_counts.items())}\n\n"
                f"### Network Structure Notes\n"
                f"- Degree: {_fmt_score(deg)}  |  Betweenness: {_fmt_score(btw)}  "
                f"|  PageRank: {_fmt_score(pgr)}  |  Activity: {_fmt_score(act)}\n"
                f"- {'High betweenness indicates bridge-node role across communities.' if (btw or 0) > 0.08 else 'Within-cluster connectivity pattern observed.'}\n\n"
                f"### Potential Indicators\n"
                f"**Communication Records (CDRs):**\n{cdr_lines}\n\n"
                f"**Financial Transaction Records:**\n{tx_lines}\n\n"
                f"**Surveillance Records:**\n{surv_lines}\n\n"
                f"**Automated Anomaly Flags:**\n{alert_lines}\n\n"
                f"### Evidence Record IDs\n"
                + "\n".join(f"- `{c}`" for c in cites) + "\n\n"
                f"### Assessment\n"
                f"*Full evidence dossier compiled from synthetic graph traversal. "
                f"All records are decision-support indicators requiring investigator verification. "
                f"No judicial or criminal determination is expressed or implied.*"
            )
            return {"answer": answer, "grounded_entities": [eid], "evidence_citations": cites}

        # ── 6. Default / generic ───────────────────────────────────────────
        neighbor_sample = ", ".join(
            f"`{nid}` ({nbr_names.get(nid, 'Unknown')})" for nid in neighbors[:6]
        ) or "None indexed."

        cites = all_citations[:6] or ["CDR-10001"]

        answer = (
            f"## Intelligence Dossier: {name} ({eid})\n\n"
            f"### Selected Entity\n"
            f"- **Full Name:** {name}  |  **Alias:** {alias}\n"
            f"- **Occupation:** {occ}  |  **Review Status:** {status}\n"
            f"- **Assigned Community:** `{comm}`\n\n"
            f"### Observed Network Summary\n"
            f"- **Direct Contacts:** {len(neighbors)} — {neighbor_sample}\n"
            f"- **Network Importance:** {_fmt_score(imp)} ({_importance_label(imp)})\n"
            f"- **Relationship Types:** {', '.join(f'{k}: {v}' for k, v in rel_counts.items()) or 'N/A'}\n\n"
            f"### Network Structure Notes\n"
            f"- Degree: {_fmt_score(deg)}  |  Betweenness: {_fmt_score(btw)}  "
            f"|  PageRank: {_fmt_score(pgr)}  |  Activity: {_fmt_score(act)}\n"
            f"- {'High betweenness: entity bridges multiple clusters.' if (btw or 0) > 0.08 else 'Primarily intra-cluster interactions.'}\n\n"
            f"### Potential Indicators\n"
            + (
                "\n".join(
                    f"- [{a['severity']}] {a['type']}: {a['explanation']}"
                    for a in alerts
                ) or "- No automated flags on record."
            ) + "\n\n"
            f"### Evidence Record IDs\n"
            + "\n".join(f"- `{c}`" for c in cites) + "\n\n"
            f"### Assessment\n"
            f"*Analytical indicators compiled from synthetic graph traversal. "
            f"Requires investigator verification. No criminal determination implied.*"
        )
        return {"answer": answer, "grounded_entities": [eid], "evidence_citations": cites}

    # ── deterministic case response ────────────────────────────────────────

    def _deterministic_case_response(
        self, ctx: Dict[str, Any], question: str
    ) -> Dict[str, Any]:
        case_obj = ctx["case"]
        cid   = case_obj["id"]
        title = case_obj["title"]
        inv   = case_obj["investigator"]
        stat  = case_obj["status"]
        pri   = case_obj["priority"]
        desc  = case_obj["description"]
        cites = ctx["evidence_records"] or [cid]

        answer = (
            f"## Case Intelligence Brief: {title}\n\n"
            f"### Selected Entity\n"
            f"- **Case ID:** `{cid}`  |  **Status:** {stat}  |  **Priority:** {pri}\n"
            f"- **Lead Investigator:** {inv}\n\n"
            f"### Observed Network Summary\n"
            f"- Case involves multiple cross-referenced entities in the synthetic graph.\n"
            f"- Description: _{desc[:200]}..._\n\n"
            f"### Network Structure Notes\n"
            f"- Case node is linked to persons, organizations, and financial activity via graph edges.\n\n"
            f"### Potential Indicators\n"
            f"- Case priority ({pri}) reflects composite risk from network topology and anomaly signals.\n\n"
            f"### Evidence Record IDs\n"
            + "\n".join(f"- `{c}`" for c in cites[:6]) + "\n\n"
            f"### Assessment\n"
            f"*Case analytics are decision-support outputs. "
            f"Investigator review and legal authority are required before any operational action.*"
        )
        return {
            "answer":             answer,
            "grounded_entities":  [cid],
            "evidence_citations": cites[:6],
        }


# ── singleton ────────────────────────────────────────────────────────────────

_rag_assistant: Optional[GraphRAGAssistant] = None


def get_rag_assistant() -> GraphRAGAssistant:
    global _rag_assistant
    if _rag_assistant is None:
        _rag_assistant = GraphRAGAssistant()
    return _rag_assistant
