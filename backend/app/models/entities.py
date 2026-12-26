from sqlalchemy import Column, String, Float, Integer, DateTime, Text, ForeignKey
from datetime import datetime
from app.database.connection import Base


class Person(Base):
    __tablename__ = "persons"

    id = Column(String(50), primary_key=True, index=True) # e.g. P001
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    alias = Column(String(100), nullable=True)
    date_of_birth = Column(String(20), nullable=True)
    national_id = Column(String(50), nullable=True)
    occupation = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    community_id = Column(String(20), nullable=True, index=True)
    network_importance = Column(Float, default=0.0)
    degree_centrality = Column(Float, default=0.0)
    betweenness_centrality = Column(Float, default=0.0)
    pagerank = Column(Float, default=0.0)
    activity_score = Column(Float, default=0.0)
    review_status = Column(String(50), default="Requires Investigator Review")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


class Phone(Base):
    __tablename__ = "phones"

    id = Column(String(50), primary_key=True, index=True) # e.g. PH001
    phone_number = Column(String(50), unique=True, nullable=False, index=True)
    imei = Column(String(50), nullable=True)
    imsi = Column(String(50), nullable=True)
    carrier = Column(String(100), nullable=True)
    registered_owner_id = Column(String(50), ForeignKey("persons.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(String(50), primary_key=True, index=True) # e.g. V001
    license_plate = Column(String(50), unique=True, nullable=False, index=True)
    vin = Column(String(100), nullable=True)
    make = Column(String(50), nullable=False)
    model = Column(String(50), nullable=False)
    color = Column(String(30), nullable=True)
    year = Column(Integer, nullable=True)
    registered_owner_id = Column(String(50), ForeignKey("persons.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Location(Base):
    __tablename__ = "locations"

    id = Column(String(50), primary_key=True, index=True) # e.g. L001
    name = Column(String(150), nullable=False)
    address = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location_type = Column(String(50), nullable=True) # e.g. Warehouse, Port, Residence, Hotel
    created_at = Column(DateTime, default=datetime.utcnow)


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String(50), primary_key=True, index=True) # e.g. ORG001
    name = Column(String(150), nullable=False, index=True)
    registration_number = Column(String(100), nullable=True)
    org_type = Column(String(50), nullable=True) # e.g. Logistics, Import/Export, Shell Corp
    registered_address = Column(String(255), nullable=True)
    primary_contact_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    id = Column(String(50), primary_key=True, index=True) # e.g. ACC001
    account_number = Column(String(50), unique=True, nullable=False, index=True)
    bank_name = Column(String(100), nullable=False)
    iban = Column(String(50), nullable=True)
    swift_code = Column(String(20), nullable=True)
    currency = Column(String(10), default="USD")
    balance = Column(Float, default=0.0)
    owner_person_id = Column(String(50), ForeignKey("persons.id"), nullable=True)
    owner_org_id = Column(String(50), ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Case(Base):
    __tablename__ = "cases"

    id = Column(String(50), primary_key=True, index=True) # e.g. CASE-2026-001
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="OPEN", index=True) # OPEN, UNDER INVESTIGATION, CLOSED
    priority = Column(String(20), default="HIGH") # HIGH, MEDIUM, LOW
    lead_investigator = Column(String(100), nullable=False)
    created_date = Column(DateTime, default=datetime.utcnow)
    closed_date = Column(DateTime, nullable=True)
