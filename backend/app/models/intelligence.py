from sqlalchemy import Column, String, Float, Integer, DateTime, Text, ForeignKey, JSON
from datetime import datetime
from app.database.connection import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(50), primary_key=True, index=True) # e.g. ALT-001
    entity_type = Column(String(50), nullable=False) # Person, Vehicle, Location, Account
    entity_id = Column(String(50), nullable=False, index=True)
    case_id = Column(String(50), ForeignKey("cases.id"), nullable=True, index=True)
    alert_type = Column(String(100), nullable=False) # e.g. Unusual Communication Activity, Rapid Transaction Sequence
    severity = Column(String(20), default="MEDIUM", index=True) # HIGH, MEDIUM, LOW
    confidence = Column(Float, default=0.85)
    status = Column(String(30), default="NEW", index=True) # NEW, UNDER REVIEW, RESOLVED
    explanation = Column(Text, nullable=False)
    source_evidence_id = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class GraphEdgeRecord(Base):
    """Relational representation of graph edges for SQL queries and persistence."""
    __tablename__ = "graph_edge_records"

    id = Column(String(100), primary_key=True) # source_rel_target
    source_id = Column(String(50), nullable=False, index=True)
    source_type = Column(String(50), nullable=False)
    target_id = Column(String(50), nullable=False, index=True)
    target_type = Column(String(50), nullable=False)
    relationship = Column(String(50), nullable=False, index=True) # CALLED, TRANSFERRED, etc.
    confidence = Column(Float, default=0.95)
    source_file = Column(String(100), default="EVIDENCE_RECORD_2026.csv")
    source_record_id = Column(String(50), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    username = Column(String(50), nullable=False, index=True)
    role = Column(String(30), nullable=False)
    action = Column(String(100), nullable=False) # Login, Logout, Person Viewed, Case Opened, etc.
    resource = Column(String(200), nullable=True) # e.g. Person:P001, Case:CASE-2026-001
    status = Column(String(20), default="SUCCESS")
    ip_address = Column(String(50), default="127.0.0.1")
    details = Column(Text, nullable=True)


class ReportRecord(Base):
    __tablename__ = "report_records"

    id = Column(String(50), primary_key=True, index=True) # REP-2026-001
    case_id = Column(String(50), nullable=True)
    entity_id = Column(String(50), nullable=True)
    title = Column(String(200), nullable=False)
    generated_by = Column(String(50), nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)
    content_json = Column(JSON, nullable=False)
