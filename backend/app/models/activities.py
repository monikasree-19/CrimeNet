from sqlalchemy import Column, String, Float, Integer, DateTime, Text, ForeignKey
from datetime import datetime
from app.database.connection import Base


class CallRecord(Base):
    __tablename__ = "call_records"

    id = Column(String(50), primary_key=True, index=True) # e.g. CDR-10001
    caller_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True, index=True)
    receiver_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True, index=True)
    caller_phone_id = Column(String(50), ForeignKey("phones.id"), nullable=True)
    receiver_phone_id = Column(String(50), ForeignKey("phones.id"), nullable=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    duration_seconds = Column(Integer, default=0)
    cell_tower_id = Column(String(50), nullable=True)
    source_file = Column(String(100), default="CDR_2026_SYNTHETIC.csv")
    confidence = Column(Float, default=0.99)


class FinancialTransaction(Base):
    __tablename__ = "financial_transactions"

    id = Column(String(50), primary_key=True, index=True) # e.g. TX-20001
    sender_account_id = Column(String(50), ForeignKey("bank_accounts.id"), nullable=True)
    receiver_account_id = Column(String(50), ForeignKey("bank_accounts.id"), nullable=True)
    sender_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True, index=True)
    receiver_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    timestamp = Column(DateTime, nullable=False, index=True)
    transaction_type = Column(String(50), default="Wire Transfer") # Wire, Rapid Transfer, Cash Deposit
    source_file = Column(String(100), default="FIN_TX_2026_SYNTHETIC.csv")
    confidence = Column(Float, default=0.98)


class LocationEvent(Base):
    __tablename__ = "location_events"

    id = Column(String(50), primary_key=True, index=True) # e.g. SURV-30001
    person_id = Column(String(50), ForeignKey("persons.id"), nullable=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id"), nullable=True, index=True)
    location_id = Column(String(50), ForeignKey("locations.id"), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    event_type = Column(String(50), default="ANPR Detection") # ANPR Detection, CCTV Observation, Cell Triangulation
    source_file = Column(String(100), default="SURVEILLANCE_2026_SYNTHETIC.csv")
    confidence = Column(Float, default=0.95)
    notes = Column(Text, nullable=True)


class CaseEntityAssociation(Base):
    __tablename__ = "case_entity_associations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(String(50), ForeignKey("cases.id"), nullable=False, index=True)
    entity_type = Column(String(50), nullable=False) # Person, Vehicle, Location, Phone, Organization, Account
    entity_id = Column(String(50), nullable=False, index=True)
    role = Column(String(100), default="Subject of Interest")
    created_at = Column(DateTime, default=datetime.utcnow)


class GeneralEvent(Base):
    __tablename__ = "general_events"

    id = Column(String(50), primary_key=True, index=True) # e.g. EVT-40001
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    location_id = Column(String(50), ForeignKey("locations.id"), nullable=True)
    case_id = Column(String(50), ForeignKey("cases.id"), nullable=True, index=True)
    primary_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True, index=True)
    source_file = Column(String(100), default="INCIDENT_REPORTS_2026.json")
