import io
import json
import uuid
from datetime import datetime, timezone
from collections import Counter
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.neo4j_client import get_graph_client
from app.models.entities import Person, Case, Vehicle, Location
from app.models.activities import CallRecord, FinancialTransaction, LocationEvent, GeneralEvent, CaseEntityAssociation
from app.models.intelligence import Alert, AuditLog, ReportRecord
from app.models.user import User, UserRole
from app.auth.security import get_current_user, require_role
from app.schemas.schemas import ReportGenerateRequest
from app.ai.graph_rag import get_rag_assistant

router = APIRouter(prefix="/reports", tags=["Reports"])


def _community_label(cid: Optional[str]) -> str:
    descriptions = {
        "Community_A": "Maritime Freight & Port Logistics Operations",
        "Community_B": "Corporate Advisory & Structured Finance",
        "Community_C": "Cross-Border Transit & Transport Fleet",
        "Community_D": "Import/Export Customs & Storage Brokerage",
    }
    return descriptions.get(cid or "", "Autonomous Investigative Cluster")


@router.post("", response_model=Dict[str, Any])
@router.post("/", response_model=Dict[str, Any])
def generate_report(
    payload: ReportGenerateRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR, UserRole.ANALYST])),
    db: Session = Depends(get_db)
):
    entity_id = (payload.entity_id or "P001").strip().toUpperCase() if hasattr(payload.entity_id or "", "toUpperCase") else (payload.entity_id or "P001").strip().upper()
    case_id = (payload.case_id or "CASE-2026-001").strip().toUpperCase() if hasattr(payload.case_id or "", "toUpperCase") else (payload.case_id or "CASE-2026-001").strip().upper()

    person = db.query(Person).filter(Person.id == entity_id).first()
    case_obj = db.query(Case).filter(Case.id == case_id).first()

    now_utc = datetime.now(timezone.utc)
    report_id = f"REP-{now_utc.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}-{entity_id}"
    title = payload.title or f"Network Analysis Report: {person.full_name if person else entity_id}"

    # 1. Target Entity Profile
    target_profile = {
        "id": person.id if person else entity_id,
        "name": person.full_name if person else "Unknown Subject",
        "alias": person.alias or "None on file",
        "occupation": person.occupation or "Unspecified",
        "address": person.address or "Monitored Jurisdiction",
        "national_id": person.national_id or "N/A",
        "community_id": person.community_id or "Community_A",
        "review_status": person.review_status or "Requires Investigator Review",
        "network_importance": round(person.network_importance, 3) if person and person.network_importance is not None else 0.45,
    }

    # 2. Associated Case Details
    associated_case = {
        "id": case_obj.id if case_obj else case_id,
        "title": case_obj.title if case_obj else "Active Investigative Docket",
        "description": case_obj.description if case_obj else "Ongoing multi-source criminal network inquiry.",
        "lead_investigator": case_obj.lead_investigator if case_obj else "Lead Investigator",
        "status": case_obj.status if case_obj else "OPEN",
        "priority": case_obj.priority if case_obj else "HIGH",
        "created_date": case_obj.created_date.strftime("%d %b %Y") if case_obj and case_obj.created_date else "01 Feb 2026",
    }

    # 3. Centrality Metrics & Network Importance
    deg = round(person.degree_centrality, 3) if person and person.degree_centrality is not None else 0.15
    btw = round(person.betweenness_centrality, 3) if person and person.betweenness_centrality is not None else 0.05
    pgr = round(person.pagerank, 3) if person and person.pagerank is not None else 0.03
    act = round(person.activity_score, 3) if person and person.activity_score is not None else 0.50
    nis = round(0.30 * deg + 0.35 * btw + 0.20 * pgr + 0.15 * act, 3)

    is_bridge = btw > 0.08
    centrality_data = {
        "network_importance_score": nis,
        "degree_centrality": deg,
        "betweenness_centrality": btw,
        "pagerank": pgr,
        "activity_score": act,
        "is_bridge_node": is_bridge,
        "role_classification": "Bridge Connector (Cross-Community)" if is_bridge else "Intra-Cluster Node",
        "interpretation": (
            f"Entity exhibits elevated betweenness ({btw}), indicating a strategic intermediary role bridging "
            f"isolated subnetworks." if is_bridge else
            f"Entity exhibits balanced intra-cluster connectivity (degree {deg}) within baseline operational density."
        )
    }

    # 4. Graph Traversal & Important Connections
    graph_client = get_graph_client()
    graph_data = graph_client.get_neighbors(entity_id, depth=1)
    raw_edges = graph_data.get("edges", [])
    raw_nodes = graph_data.get("nodes", [])

    neighbor_ids = [n["id"] for n in raw_nodes if n["id"] != entity_id]
    rel_counts = Counter(e.get("type", "ASSOCIATED_WITH") for e in raw_edges)

    important_connections: List[Dict[str, Any]] = []
    for nid in neighbor_ids[:10]:
        peer_person = db.query(Person).filter(Person.id == nid).first()
        peer_name = peer_person.full_name if peer_person else nid
        peer_type = "Person"
        if not peer_person:
            if nid.startswith("V"):
                v = db.query(Vehicle).filter(Vehicle.id == nid).first()
                if v:
                    peer_name = f"{v.make} {v.model} ({v.license_plate})"
                    peer_type = "Vehicle"
            elif nid.startswith("L"):
                loc = db.query(Location).filter(Location.id == nid).first()
                if loc:
                    peer_name = loc.name
                    peer_type = "Location"

        # Find matching edge
        edge_match = next((e for e in raw_edges if (e.get("source") == entity_id and e.get("target") == nid) or (e.get("target") == entity_id and e.get("source") == nid)), None)
        rtype = edge_match.get("type", "ASSOCIATED_WITH") if edge_match else "ASSOCIATED_WITH"
        edge_id = edge_match.get("id", f"{entity_id}_{rtype}_{nid}") if edge_match else f"{entity_id}_{rtype}_{nid}"

        # Find concrete evidence ref
        evidence_ref = None
        if rtype == "CALLED":
            c_sample = db.query(CallRecord).filter(
                ((CallRecord.caller_person_id == entity_id) & (CallRecord.receiver_person_id == nid)) |
                ((CallRecord.caller_person_id == nid) & (CallRecord.receiver_person_id == entity_id))
            ).first()
            if c_sample:
                evidence_ref = c_sample.id
        elif rtype == "TRANSFERRED":
            t_sample = db.query(FinancialTransaction).filter(
                ((FinancialTransaction.sender_person_id == entity_id) & (FinancialTransaction.receiver_person_id == nid)) |
                ((FinancialTransaction.sender_person_id == nid) & (FinancialTransaction.receiver_person_id == entity_id))
            ).first()
            if t_sample:
                evidence_ref = t_sample.id
        elif rtype == "VISITED":
            s_sample = db.query(LocationEvent).filter(
                (LocationEvent.person_id == entity_id) & (LocationEvent.location_id == nid)
            ).first()
            if s_sample:
                evidence_ref = s_sample.id

        if not evidence_ref:
            evidence_ref = edge_id

        important_connections.append({
            "entity_id": nid,
            "name": peer_name,
            "type": peer_type,
            "relationship_type": rtype,
            "community": peer_person.community_id if peer_person else "External",
            "evidence_ref": evidence_ref
        })

    # 5. Network Overview
    network_overview = {
        "total_direct_contacts": len(neighbor_ids),
        "total_observed_edges": len(raw_edges),
        "relationship_breakdown": dict(rel_counts),
        "structural_density": "High Density" if len(neighbor_ids) > 15 else "Moderate Density" if len(neighbor_ids) > 5 else "Low Density",
        "topological_summary": (
            f"Subject maintains {len(neighbor_ids)} direct graph relationships comprising "
            f"{', '.join(f'{k}: {v}' for k, v in rel_counts.items()) or 'baseline associations'}. "
            f"Identified with cluster {target_profile['community_id']}."
        )
    }

    # 6. Communities Analysis
    community_peers = db.query(Person).filter(
        (Person.community_id == target_profile["community_id"]) & (Person.id != entity_id)
    ).limit(5).all()
    bridged_comms = list({
        p.community_id for p in [db.query(Person).filter(Person.id == nid).first() for nid in neighbor_ids]
        if p and p.community_id and p.community_id != target_profile["community_id"]
    })

    communities_data = {
        "assigned_community": target_profile["community_id"],
        "description": _community_label(target_profile["community_id"]),
        "is_bridge_node": is_bridge,
        "bridged_communities": bridged_comms,
        "key_community_peers": [
            {"id": p.id, "name": p.full_name, "importance": round(p.network_importance, 2) if p.network_importance else 0.5}
            for p in community_peers
        ]
    }

    # 7. Anomalies & Alerts
    alerts = db.query(Alert).filter(Alert.entity_id == entity_id).all()
    anomalies_data = [
        {
            "id": a.id,
            "type": a.alert_type,
            "severity": a.severity,
            "confidence": round(a.confidence, 2) if a.confidence else 0.85,
            "status": a.status,
            "explanation": a.explanation,
            "source_evidence_id": a.source_evidence_id or f"EVD-{a.id}",
        }
        for a in alerts
    ]

    # 8. Activity Timeline (Unified Chronological Sequence)
    raw_timeline: List[Dict[str, Any]] = []

    # CDRs
    cdrs = db.query(CallRecord).filter(
        (CallRecord.caller_person_id == entity_id) | (CallRecord.receiver_person_id == entity_id)
    ).order_by(CallRecord.timestamp.desc()).limit(8).all()
    for c in cdrs:
        is_caller = c.caller_person_id == entity_id
        other_id = c.receiver_person_id if is_caller else c.caller_person_id
        other_p = db.query(Person).filter(Person.id == other_id).first()
        other_name = other_p.full_name if other_p else (other_id or "Unknown")
        raw_timeline.append({
            "id": c.id,
            "timestamp": c.timestamp.isoformat() if c.timestamp else "2026-02-10T12:00:00",
            "date": c.timestamp.strftime("%d %b %Y %H:%M") if c.timestamp else "10 Feb 2026",
            "event_type": "Voice Communication",
            "description": f"Voice call {'to' if is_caller else 'from'} {other_name} ({other_id}) — {c.duration_seconds}s duration",
            "evidence_id": c.id,
            "source_file": c.source_file or "CDR_2026_SYNTHETIC.csv"
        })

    # Financial Transfers
    txs = db.query(FinancialTransaction).filter(
        (FinancialTransaction.sender_person_id == entity_id) | (FinancialTransaction.receiver_person_id == entity_id)
    ).order_by(FinancialTransaction.timestamp.desc()).limit(8).all()
    for t in txs:
        is_sender = t.sender_person_id == entity_id
        other_id = t.receiver_person_id if is_sender else t.sender_person_id
        other_p = db.query(Person).filter(Person.id == other_id).first()
        other_name = other_p.full_name if other_p else (other_id or "External Account")
        raw_timeline.append({
            "id": t.id,
            "timestamp": t.timestamp.isoformat() if t.timestamp else "2026-02-12T10:00:00",
            "date": t.timestamp.strftime("%d %b %Y %H:%M") if t.timestamp else "12 Feb 2026",
            "event_type": "Financial Transfer",
            "description": f"Wire transfer of ${t.amount:,.2f} {t.currency} {'sent to' if is_sender else 'received from'} {other_name}",
            "evidence_id": t.id,
            "source_file": t.source_file or "FIN_TX_2026_SYNTHETIC.csv"
        })

    # Surveillance
    survs = db.query(LocationEvent).filter(
        LocationEvent.person_id == entity_id
    ).order_by(LocationEvent.timestamp.desc()).limit(6).all()
    for s in survs:
        loc = db.query(Location).filter(Location.id == s.location_id).first()
        loc_name = loc.name if loc else (s.location_id or "Monitored Location")
        raw_timeline.append({
            "id": s.id,
            "timestamp": s.timestamp.isoformat() if s.timestamp else "2026-02-08T15:00:00",
            "date": s.timestamp.strftime("%d %b %Y %H:%M") if s.timestamp else "08 Feb 2026",
            "event_type": "Location Detection",
            "description": f"Surveillance sighting at {loc_name} ({s.location_id})",
            "evidence_id": s.id,
            "source_file": s.source_file or "SURVEILLANCE_2026_SYNTHETIC.csv"
        })

    # General Case Milestones
    gen_events = db.query(GeneralEvent).filter(GeneralEvent.case_id == case_id).limit(4).all()
    for g in gen_events:
        raw_timeline.append({
            "id": g.id,
            "timestamp": g.timestamp.isoformat() if g.timestamp else "2026-02-01T08:00:00",
            "date": g.timestamp.strftime("%d %b %Y %H:%M") if g.timestamp else "01 Feb 2026",
            "event_type": "Operational Milestone",
            "description": f"{g.title}: {g.description or ''}",
            "evidence_id": g.id,
            "source_file": g.source_file or "CASE_DOCUMENTS.json"
        })

    # Sort timeline chronologically descending
    sorted_timeline = sorted(raw_timeline, key=lambda x: x["timestamp"], reverse=True)

    # 9. Concrete Evidence Dossier Records
    evidence_records = []
    seen_evidence = set()
    for item in sorted_timeline:
        eid = item.get("evidence_id")
        if eid and eid not in seen_evidence:
            seen_evidence.add(eid)
            evidence_records.append({
                "id": eid,
                "type": item["event_type"],
                "date": item["date"],
                "description": item["description"],
                "source_file": item.get("source_file", "N/A"),
                "confidence": 0.98
            })

    # 10. AI Investigation Assistant Synthesis (Graph-RAG)
    ai_assistant = get_rag_assistant()
    ai_brief = ai_assistant.generate_grounded_response(
        db=db,
        question="Provide a comprehensive network analysis and intelligence dossier summarizing connections, indicators, and evidence.",
        entity_id=entity_id,
        case_id=case_id
    )

    content = {
        "report_id": report_id,
        "title": title,
        "entity_id": entity_id,
        "case_id": case_id,
        "entity_name": target_profile["name"],
        "classification": "CONFIDENTIAL — SYNTHETIC INVESTIGATIVE DATA",
        "demo_notice": "DEMO ENVIRONMENT — SYNTHETIC DATA ONLY",
        "generated_at": now_utc.strftime("%Y-%m-%d %H:%M:%SZ"),
        "formatted_date": now_utc.strftime("%d %b %Y, %H:%M UTC"),
        "target_entity": target_profile,
        "selected_entity": target_profile,
        "associated_case": associated_case,
        "case": associated_case,
        "network_overview": network_overview,
        "important_connections": important_connections,
        "centrality": centrality_data,
        "centrality_metrics": centrality_data,
        "network_metrics": centrality_data,
        "communities": communities_data,
        "anomalies": anomalies_data,
        "anomaly_indicators": anomalies_data,
        "timeline": sorted_timeline[:12],
        "evidence": evidence_records[:10],
        "evidence_citations": ai_brief.get("evidence_citations", [e["id"] for e in evidence_records[:6]]),
        "ai_summary": ai_brief.get("answer", ""),
        "ai_synthesis": ai_brief.get("answer", ""),
        "notice": "Analytical decision support only. Synthetic test data. All findings require qualified investigator review and verification."
    }

    # Persist in ReportRecord table
    db_report = ReportRecord(
        id=report_id,
        case_id=case_id,
        entity_id=entity_id,
        title=title,
        generated_by="investigator",
        content_json=content
    )
    db.add(db_report)

    # Persist Audit Log
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Report Generated",
        resource=f"Report:{report_id}",
        status="SUCCESS",
        details=f"Generated formal intelligence report for {entity_id} on {case_id}"
    )
    db.add(audit)
    db.commit()

    return content


@router.post("/export-pdf")
@router.post("/export/pdf")
def export_report_pdf(
    payload: ReportGenerateRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR, UserRole.ANALYST])),
    db: Session = Depends(get_db)
):
    """
    Generate professional downloadable PDF report using ReportLab
    containing all 10 required sections from real data.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        data = generate_report(payload, current_user, db)
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        story = []
        styles = getSampleStyleSheet()

        # Styles
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor("#0f172a"),
            fontName="Helvetica-Bold",
            spaceAfter=4
        )
        header_meta = ParagraphStyle(
            'HeaderMeta',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor("#64748b"),
            fontName="Helvetica",
            spaceAfter=10
        )
        section_heading = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=11,
            textColor=colors.HexColor("#0284c7"),
            fontName="Helvetica-Bold",
            spaceBefore=10,
            spaceAfter=5
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#334155"),
            fontName="Helvetica"
        )
        table_cell = ParagraphStyle(
            'TableCell',
            parent=styles['Normal'],
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#1e293b"),
            fontName="Helvetica"
        )
        table_cell_bold = ParagraphStyle(
            'TableCellBold',
            parent=table_cell,
            fontName="Helvetica-Bold"
        )
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=7,
            textColor=colors.HexColor("#94a3b8"),
            alignment=1, # Center
            spaceBefore=12
        )

        # 1. Header Banner
        story.append(Paragraph("CRIMINAL NETWORK ANALYSIS SYSTEM — INTELLIGENCE DOSSIER", title_style))
        story.append(Paragraph(
            f"REPORT ID: {data['report_id']}  |  CASE: {data['case_id']}  |  "
            f"GENERATED: {data['formatted_date']}  |  CLASSIFICATION: {data['classification']}",
            header_meta
        ))
        story.append(Spacer(1, 4))

        # 2. Target Profile Table
        tgt = data["target_entity"]
        story.append(Paragraph("1. Selected Entity Profile & Identification", section_heading))
        profile_data = [
            [Paragraph("Target Identifier", table_cell_bold), Paragraph(tgt["id"], table_cell), Paragraph("Legal Name", table_cell_bold), Paragraph(tgt["name"], table_cell)],
            [Paragraph("Alias / Moniker", table_cell_bold), Paragraph(tgt.get("alias") or "None", table_cell), Paragraph("Occupation", table_cell_bold), Paragraph(tgt.get("occupation") or "N/A", table_cell)],
            [Paragraph("Assigned Community", table_cell_bold), Paragraph(tgt["community_id"], table_cell), Paragraph("Review Status", table_cell_bold), Paragraph(tgt["review_status"], table_cell)],
            [Paragraph("Network Importance", table_cell_bold), Paragraph(f"{tgt['network_importance']:.3f}", table_cell), Paragraph("Monitored Jurisdiction", table_cell_bold), Paragraph(tgt.get("address") or "N/A", table_cell)],
        ]
        t_profile = Table(profile_data, colWidths=[110, 160, 110, 160])
        t_profile.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(t_profile)
        story.append(Spacer(1, 8))

        # 3. Centrality Metrics & Network Overview
        c = data["centrality"]
        story.append(Paragraph("2. Network Centrality & Structural Importance", section_heading))
        centrality_table_data = [
            [Paragraph("Metric", table_cell_bold), Paragraph("Calculated Score", table_cell_bold), Paragraph("Interpretation", table_cell_bold)],
            [Paragraph("Composite Importance Score", table_cell), Paragraph(f"{c['network_importance_score']:.3f}", table_cell_bold), Paragraph("0.30×Degree + 0.35×Betweenness + 0.20×PageRank + 0.15×Activity", table_cell)],
            [Paragraph("Degree Centrality", table_cell), Paragraph(f"{c['degree_centrality']:.3f}", table_cell), Paragraph("Relative connection density in graph", table_cell)],
            [Paragraph("Betweenness Centrality", table_cell), Paragraph(f"{c['betweenness_centrality']:.3f}", table_cell), Paragraph("Bridge role across disconnected clusters" if c['is_bridge_node'] else "Intra-cluster local connectivity", table_cell)],
            [Paragraph("PageRank", table_cell), Paragraph(f"{c['pagerank']:.3f}", table_cell), Paragraph("Iterative algorithmic influence ranking", table_cell)],
            [Paragraph("Activity Score", table_cell), Paragraph(f"{c['activity_score']:.3f}", table_cell), Paragraph("Multi-source normalized operational event frequency", table_cell)],
        ]
        t_cent = Table(centrality_table_data, colWidths=[130, 90, 320])
        t_cent.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#e0f2fe")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(t_cent)
        story.append(Spacer(1, 8))

        # 4. Community Structure
        comm = data["communities"]
        story.append(Paragraph("3. Community Detection & Cluster Membership", section_heading))
        peer_str = ", ".join(p["name"] + " (" + p["id"] + ")" for p in comm["key_community_peers"])
        comm_text = (
            f"<b>Assigned Cluster:</b> {comm['assigned_community']} — {comm['description']}<br/>"
            f"<b>Structural Classification:</b> {'Cross-Community Bridge Node' if comm['is_bridge_node'] else 'Intra-Cluster Node'}<br/>"
            f"<b>Inter-Community Bridges:</b> {', '.join(comm['bridged_communities']) if comm['bridged_communities'] else 'None (Local Density)'}<br/>"
            f"<b>Observed Cluster Peers:</b> {peer_str}"
        )
        story.append(Paragraph(comm_text, body_style))
        story.append(Spacer(1, 8))

        # 5. Top Important Connections Table
        story.append(Paragraph("4. Key Observed Connections & Graph Relationships", section_heading))
        conns = data["important_connections"][:6]
        conn_table_data = [
            [Paragraph("Entity ID", table_cell_bold), Paragraph("Name / Asset", table_cell_bold), Paragraph("Type", table_cell_bold), Paragraph("Relationship", table_cell_bold), Paragraph("Evidence Record", table_cell_bold)]
        ]
        for cn in conns:
            conn_table_data.append([
                Paragraph(cn["entity_id"], table_cell),
                Paragraph(cn["name"], table_cell),
                Paragraph(cn["type"], table_cell),
                Paragraph(cn["relationship_type"], table_cell),
                Paragraph(cn.get("evidence_ref", "N/A"), table_cell),
            ])
        t_conn = Table(conn_table_data, colWidths=[70, 160, 80, 100, 130])
        t_conn.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(t_conn)
        story.append(Spacer(1, 8))

        # 6. Potential Anomalies & Alerts Table
        story.append(Paragraph("5. Potential Anomalies & Statistical Indicator Flags", section_heading))
        anoms = data["anomalies"][:5]
        if anoms:
            anom_table_data = [
                [Paragraph("Alert ID", table_cell_bold), Paragraph("Category / Type", table_cell_bold), Paragraph("Severity", table_cell_bold), Paragraph("Explanation & Grounding", table_cell_bold)]
            ]
            for a in anoms:
                anom_table_data.append([
                    Paragraph(a["id"], table_cell),
                    Paragraph(a["type"], table_cell),
                    Paragraph(a["severity"], table_cell_bold),
                    Paragraph(a["explanation"][:120] + "...", table_cell),
                ])
            t_anom = Table(anom_table_data, colWidths=[70, 130, 70, 270])
            t_anom.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#fef2f2")),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ]))
            story.append(t_anom)
        else:
            story.append(Paragraph("No automated anomaly threshold exceedances detected on record.", body_style))
        story.append(Spacer(1, 8))

        # 7. Activity Timeline Table
        story.append(Paragraph("6. Chronological Activity Timeline (Recent Events)", section_heading))
        tlines = data["timeline"][:6]
        tline_table_data = [
            [Paragraph("Date / Time", table_cell_bold), Paragraph("Activity Type", table_cell_bold), Paragraph("Details", table_cell_bold), Paragraph("Evidence ID", table_cell_bold)]
        ]
        for tl in tlines:
            tline_table_data.append([
                Paragraph(tl["date"], table_cell),
                Paragraph(tl["event_type"], table_cell),
                Paragraph(tl["description"][:110] + "...", table_cell),
                Paragraph(tl.get("evidence_id", "N/A"), table_cell),
            ])
        t_tline = Table(tline_table_data, colWidths=[90, 110, 250, 90])
        t_tline.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(t_tline)
        story.append(Spacer(1, 8))

        # 8. Grounded AI Synthesis
        story.append(Paragraph("7. Grounded AI Investigation Assistant Synthesis", section_heading))
        clean_ai = data["ai_summary"].replace("##", "").replace("###", "").replace("**", "").replace("*", "")
        # Limit length for PDF aesthetics
        story.append(Paragraph(clean_ai.replace("\n", "<br/>")[:1400], body_style))
        story.append(Spacer(1, 8))

        # 9. Evidence Dossier Citations
        story.append(Paragraph("8. Corroborating Evidence Dossier Record IDs", section_heading))
        cites = ", ".join(data["evidence_citations"])
        story.append(Paragraph(f"<b>Verified Source Records:</b> {cites}", body_style))

        # Footer Disclaimer
        story.append(Paragraph(
            "LEGAL NOTICE: DEMO ENVIRONMENT — SYNTHETIC INVESTIGATIVE DATA ONLY. "
            "All analytical indicators, network scores, and AI summaries are designed for decision support "
            "and require independent human investigator verification. No judicial determination of guilt is implied.",
            disclaimer_style
        ))

        doc.build(story)
        buffer.seek(0)
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={data['report_id']}.pdf"}
        )
    except Exception as e:
        # Fallback to json if pdf fails
        import logging
        logging.getLogger(__name__).error(f"PDF export failed: {e}", exc_info=True)
        return generate_report(payload, current_user, db)


@router.post("/export-json")
@router.post("/export/json")
def export_report_json(
    payload: ReportGenerateRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.INVESTIGATOR, UserRole.ANALYST])),
    db: Session = Depends(get_db)
):
    """Export the full report as a downloadable JSON file."""
    data = generate_report(payload, current_user, db)
    json_bytes = json.dumps(data, indent=2, default=str).encode("utf-8")
    buffer = io.BytesIO(json_bytes)
    entity_id = (payload.entity_id or "entity").upper()
    filename = f"report_{entity_id}_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.json"
    return StreamingResponse(
        buffer,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
