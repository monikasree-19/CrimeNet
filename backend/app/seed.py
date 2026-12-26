"""
AI-Powered Criminal Network Analysis System
Deterministic Synthetic Dataset Generation & Database Seeder — Indian Context Localization

This module generates a fully fictional, internally-consistent intelligence dataset
localized to Indian names, locations, vehicle registrations, and financial institutions.
Seeds both PostgreSQL (or SQLite fallback) and Neo4j (with NetworkX fallback).

Decision-Support Compliance:
- Never labels individuals as 'criminals' or assigns 'criminal probability'.
- Uses analytical terms: 'Observed relationship', 'Potential anomaly',
  'Network importance', 'Requires investigator review'.
- All data is 100% synthetic and fictional.
"""

import os
import sys
import random
import logging
from datetime import datetime, timedelta

from app.database.connection import init_db, SessionLocal, engine, Base
from app.database.neo4j_client import get_graph_client
from app.auth.security import get_password_hash
from app.models.user import User, UserRole
from app.models.entities import (
    Person, Phone, Vehicle, Location, Organization, BankAccount, Case
)
from app.models.activities import (
    CallRecord, FinancialTransaction, LocationEvent, CaseEntityAssociation, GeneralEvent
)
from app.models.intelligence import (
    Alert, GraphEdgeRecord, AuditLog, ReportRecord
)
from app.graph.analytics import get_graph_analytics
from app.anomaly.detector import get_anomaly_detector

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("cna_seed")


def seed_database():
    logger.info("=" * 65)
    logger.info("SEEDING SYNTHETIC INTELLIGENCE DATASET (INDIAN CONTEXT)")
    logger.info("=" * 65)

    # Deterministic pseudo-random seed
    random.seed(42)

    # 1. Initialize DB Schema
    logger.info("[Step 1/8] Initializing SQL tables and Neo4j schema constraints...")
    init_db()
    graph_client = get_graph_client()
    graph_client.setup_constraints()

    db = SessionLocal()

    try:
        # Clean slate: delete existing records
        logger.info("[Step 2/8] Clearing existing records for clean deterministic seed...")
        db.query(Alert).delete()
        db.query(AuditLog).delete()
        db.query(ReportRecord).delete()
        db.query(GraphEdgeRecord).delete()
        db.query(GeneralEvent).delete()
        db.query(LocationEvent).delete()
        db.query(CallRecord).delete()
        db.query(FinancialTransaction).delete()
        db.query(CaseEntityAssociation).delete()
        db.query(BankAccount).delete()
        db.query(Organization).delete()
        db.query(Vehicle).delete()
        db.query(Location).delete()
        db.query(Phone).delete()
        db.query(Person).delete()
        db.query(Case).delete()
        db.query(User).delete()
        db.commit()

        # Clear in-memory graph
        graph_client.nx_graph.clear()

        # ── 2. Users ──────────────────────────────────────────────────────────
        logger.info("[Step 3/8] Seeding authenticated system users...")
        users = [
            User(
                id="USR-001",
                username="investigator",
                hashed_password=get_password_hash("demo123"),
                full_name="Chief Investigator Rajesh Verma",
                role=UserRole.INVESTIGATOR,
                is_active=True,
                created_at=datetime(2026, 1, 1, 8, 0, 0),
                last_login=datetime(2026, 8, 15, 9, 30, 0),
            ),
            User(
                id="USR-002",
                username="admin",
                hashed_password=get_password_hash("admin2026"),
                full_name="System Administrator Sunita Patel",
                role=UserRole.ADMIN,
                is_active=True,
                created_at=datetime(2026, 1, 1, 8, 0, 0),
                last_login=datetime(2026, 8, 15, 8, 15, 0),
            ),
            User(
                id="USR-003",
                username="analyst",
                hashed_password=get_password_hash("analyst2026"),
                full_name="Senior Intelligence Analyst Priya Sharma",
                role=UserRole.ANALYST,
                is_active=True,
                created_at=datetime(2026, 1, 5, 9, 0, 0),
                last_login=datetime(2026, 8, 14, 17, 45, 0),
            ),
            User(
                id="USR-004",
                username="viewer",
                hashed_password=get_password_hash("viewer2026"),
                full_name="Auditing Officer Vikram Malhotra",
                role=UserRole.VIEWER,
                is_active=True,
                created_at=datetime(2026, 2, 1, 10, 0, 0),
            ),
        ]
        db.add_all(users)
        db.commit()

        # ── 3. Persons (60 Entities across 4 Communities + Isolated) ─────────
        logger.info("[Step 4/8] Generating synthetic Persons and entity registries (Indian)...")

        # Community definitions:
        # Comm 1 (Mumbai Port Logistics): P001-P015 (P001 Hub, P015 Bridge)
        # Comm 2 (Corporate & GIFT City Finance): P016-P030 (P016 Bridge Counterpart)
        # Comm 3 (Interstate Transport Chain & Cluster): P031-P045 (P031-P035 Chain, P036-P039 Clique)
        # Comm 4 (Cyber & Encrypted Comms): P046-P058
        # Isolated: P059, P060
        person_specs = [
            # Community 1: Mumbai Port Logistics
            ("P001", "Rajesh", "Sharma", "The Operator", "1978-04-12", "AADHAAR-89210", "Port Logistics Director", "42 Marine Drive, Nariman Point, Mumbai", "Community_A"),
            ("P002", "Ananya", "Iyer", "Courier Zero", "1982-09-23", "AADHAAR-77412", "Marine Cargo Dispatcher", "118 Ballard Pier, Colaba, Mumbai", "Community_A"),
            ("P003", "Vikram", "Malhotra", "Inspector", "1975-11-04", "AADHAAR-55198", "Freight Compliance Officer", "88 Port Trust Colony, Mazgaon, Mumbai", "Community_A"),
            ("P004", "Ravi", "Sharma", "Navigator", "1985-03-17", "AADHAAR-66321", "Terminal Transport Lead", "23 JNPT Township, Navi Mumbai", "Community_A"),
            ("P005", "Suresh", "Reddy", "Foreman", "1980-07-30", "AADHAAR-44219", "Dock Operations Supervisor", "501 Ferry Wharf Road, Sewri, Mumbai", "Community_A"),
            ("P006", "Fatima", "Sheikh", "Broker", "1988-12-11", "AADHAAR-99341", "Customs Clearance Broker", "12 Bayside Crescent, Worli Sea Face, Mumbai", "Community_A"),
            ("P007", "Amit", "Patel", "Watchman", "1972-06-19", "AADHAAR-33104", "Cargo Security Supervisor", "76 Craneway Enclave, Panvel, Navi Mumbai", "Community_A"),
            ("P008", "Tariq", "Khan", "Dispatcher", "1984-01-25", "AADHAAR-88271", "Container Fleet Coordinator", "90 Cotton Green Freight Row, Mumbai", "Community_A"),
            ("P009", "Neha", "Gupta", "Auditor", "1989-08-14", "AADHAAR-11982", "Manifest Verification Clerk", "34 Malabar Hill Crest, Mumbai", "Community_A"),
            ("P010", "Rohan", "Deshmukh", "Gantry", "1981-10-08", "AADHAAR-22451", "Heavy Equipment Gantry Lead", "144 Belapur Industrial Belt, Navi Mumbai", "Community_A"),
            ("P011", "Sunita", "Rao", "Storekeeper", "1986-05-22", "AADHAAR-66712", "Bonded Warehouse Manager", "56 Kalamboli Depot Way, Navi Mumbai", "Community_A"),
            ("P012", "Deepak", "Nair", "Skipper", "1976-02-18", "AADHAAR-44983", "Harbor Tugboat Master", "8 Sassoon Docks Jetty, Colaba, Mumbai", "Community_A"),
            ("P013", "Manoj", "Yadav", "Mechanic", "1979-12-03", "AADHAAR-55829", "Marine Diesel Specialist", "202 Reay Road Dockyard, Mumbai", "Community_A"),
            ("P014", "Hassan", "Qureshi", "Bunker Lead", "1983-04-09", "AADHAAR-33918", "Marine Fuel Supply Coordinator", "71 Oil Jetty Road, Nhava Sheva, Navi Mumbai", "Community_B"),
            ("P015", "Karan", "Singhania", "The Liaison", "1980-11-15", "AADHAAR-10029", "Commercial Trade Intermediary", "15 BKC Financial Towers, Bandra East, Mumbai", "Community_A"),

            # Community 2: Corporate & GIFT City Finance
            ("P016", "Kavita", "Krishnamurthy", "The Treasurer", "1983-06-28", "AADHAAR-99014", "Wealth Management Advisor", "88 Maker Chambers VI, Nariman Point, Mumbai", "Community_B"),
            ("P017", "Alok", "Verma", "Registrar", "1977-03-05", "AADHAAR-88192", "Corporate Formation Agent", "200 Barakhamba Road, Connaught Place, New Delhi", "Community_B"),
            ("P018", "Pooja", "Mehta", "Trustee", "1986-09-14", "AADHAAR-77283", "Private Fiduciary Consultant", "45 Golf Links Enclave, New Delhi", "Community_B"),
            ("P019", "Arun", "Joshi", "Banker", "1981-01-20", "AADHAAR-66174", "Commercial Accounts Manager", "10 Parliament Street, Banking Row, New Delhi", "Community_B"),
            ("P020", "Manish", "Bansal", "Arbitrage", "1974-08-11", "AADHAAR-55065", "Trade Settlement Specialist", "77 Dalal Street, Fort, Mumbai", "Community_B"),
            ("P021", "Sanjay", "Chowdhury", "Settler", "1987-11-03", "AADHAAR-44956", "Commodity Clearing Agent", "31 GIFT City Aspire Tower, Gandhinagar", "Community_B"),
            ("P022", "Divya", "Menon", "Signatory", "1982-04-19", "AADHAAR-33847", "Holding Company Director", "150 MG Road, Bengaluru", "Community_B"),
            ("P023", "Naveen", "Kapoor", "Counsel", "1973-10-31", "AADHAAR-22738", "Corporate Law Consultant", "99 Supreme Enclave, Mayur Vihar, New Delhi", "Community_B"),
            ("P024", "Swati", "Chatterjee", "Escrow", "1985-07-07", "AADHAAR-11629", "Escrow Account Facilitator", "18 Camac Street, Park Street, Kolkata", "Community_B"),
            ("P025", "Mohit", "Agarwal", "Syndicate", "1980-02-14", "AADHAAR-99510", "Structured Finance Analyst", "64 Nehru Place Commercial Complex, New Delhi", "Community_B"),
            ("P026", "Shweta", "Bhardwaj", "Auditor B", "1988-12-05", "AADHAAR-88401", "Cross-Border Tax Consultant", "230 Sohna Road, Gurugram", "Community_B"),
            ("P027", "Gaurav", "Saxena", "Placement", "1979-05-18", "AADHAAR-77392", "Asset Placement Broker", "12 Civil Lines, North Delhi", "Community_B"),
            ("P028", "Sneha", "Kulkarni", "Fiduciary", "1984-09-09", "AADHAAR-66283", "Offshore Trust Officer", "83 Senapati Bapat Marg, Lower Parel, Mumbai", "Community_B"),
            ("P029", "Dinesh", "Thakur", "Remittance", "1976-12-22", "AADHAAR-55174", "Forex Remittance Officer", "102 Chandni Chowk Banking Enclave, Old Delhi", "Community_B"),
            ("P030", "Meera", "Sengupta", "Correspondent", "1987-03-30", "AADHAAR-44065", "Correspondent Banking Liaison", "40 Shanti Path, Chanakyapuri, New Delhi", "Community_B"),

            # Community 3: Transport Chain & Dense Cluster
            ("P031", "Nikhil", "Prasad", "Relay Alpha", "1980-04-01", "AADHAAR-33956", "Overland Freight Operator", "12 NH-48 Transport Nagar, Gurugram", "Community_C"),
            ("P032", "Madhuri", "Dixit", "Relay Bravo", "1984-08-16", "AADHAAR-22847", "Transit Hub Dispatcher", "45 Sanjay Gandhi Transport Nagar, Delhi", "Community_C"),
            ("P033", "Ajay", "Chauhan", "Relay Charlie", "1978-01-29", "AADHAAR-11738", "Intermediate Warehouse Keeper", "88 GT Road, Industrial Corridor, Ambala", "Community_C"),
            ("P034", "Kunal", "Tiwari", "Relay Delta", "1986-10-12", "AADHAAR-99629", "Regional Haulage Driver", "19 Kanpur Transport Nagar, NH-19", "Community_C"),
            ("P035", "Kamal", "Seth", "Relay Echo", "1982-05-04", "AADHAAR-88510", "Terminal Consignment Receiver", "70 Tughlakabad Container Depot, New Delhi", "Community_C"),
            ("P036", "Tarun", "Nath", "Squad Leader", "1979-09-27", "AADHAAR-77401", "Commercial Fleet Coordinator", "150 Dankuni Rail Freight Yard, Kolkata", "Community_C"),
            ("P037", "Faisal", "Qureshi", "Router", "1983-02-11", "AADHAAR-66392", "Logistics Routing Specialist", "152 Transport Hub, Bhiwandi, Maharashtra", "Community_C"),
            ("P038", "Satish", "Mishra", "Depot Boss", "1975-07-15", "AADHAAR-55283", "Rail Depot Facility Supervisor", "154 Dadri Freight Corridor Terminal, Greater Noida", "Community_C"),
            ("P039", "Geeta", "Lodha", "Expeditor", "1987-11-20", "AADHAAR-44174", "High-Priority Courier Lead", "156 Ring Road Cargo Compound, Ahmedabad", "Community_C"),
            ("P040", "Mukesh", "Bhardwaj", "Driver 1", "1985-03-08", "AADHAAR-33065", "Heavy Rig Certified Driver", "9 Baddi Industrial Foothills, Himachal Pradesh", "Community_D"),
            ("P041", "Zarina", "Begum", "Scheduler", "1988-06-17", "AADHAAR-22956", "Intermodal Transfer Agent", "67 Whitefield Container Depot, Bengaluru", "Community_C"),
            ("P042", "Ramesh", "Khatri", "Border Hand", "1977-12-02", "AADHAAR-11847", "Cross-Border Permits Expediter", "3 Attari ICP Enclosure, Amritsar", "Community_C"),
            ("P043", "Vandana", "Dubey", "Customs Run", "1982-08-25", "AADHAAR-99738", "Transit Document Courier", "48 Raxaul Border Road, Bihar", "Community_C"),
            ("P044", "Inderjit", "Singh", "Depot Guard", "1980-05-14", "AADHAAR-88629", "Freight Yard Security Incharge", "12 Siding Gate, Ludhiana Dry Port", "Community_C"),
            ("P045", "Siddharth", "Nair", "Fleet Service", "1986-01-30", "AADHAAR-77510", "Commercial Transport Mechanic", "84 Peenya Industrial Strip, Bengaluru", "Community_C"),

            # Community 4: Encrypted Comms & Cyber Technology
            ("P046", "Zubin", "Contractor", "Cipher", "1989-07-21", "AADHAAR-66401", "Telecom Hardware Specialist", "404 Electronic City Phase 1, Bengaluru", "Community_D"),
            ("P047", "Madhavi", "Lata", "Switch", "1991-03-15", "AADHAAR-55392", "VoIP Protocol Architect", "12 HITEC City Cyber Gateway, Hyderabad", "Community_D"),
            ("P048", "Lokesh", "Naidu", "SIM Master", "1984-11-09", "AADHAAR-44283", "Cellular Hardware Reseller", "99 SP Road Electronics Market, Bengaluru", "Community_D"),
            ("P049", "Charu", "Bhatnagar", "Spectre", "1990-09-02", "AADHAAR-33174", "RF Counter-Surveillance Tech", "21 Sector 62 Cyber Compound, Noida", "Community_D"),
            ("P050", "Dhananjay", "Prasad", "Tower Lead", "1982-01-18", "AADHAAR-22065", "Cell Tower Systems Rigging Tech", "50 Nandi Hills Antenna Ridge, Bengaluru", "Community_D"),
            ("P051", "Kavya", "Pillai", "Telemetry", "1988-04-26", "AADHAAR-11956", "Fleet Telemetry Analyst", "8 Infopark Expressway, Kochi", "Community_D"),
            ("P052", "Arjun", "Patel", "Relay Tech", "1985-12-10", "AADHAAR-99847", "Microwave Link Engineer", "14 Satellite Road, Bodakdev, Ahmedabad", "Community_D"),
            ("P053", "Lalit", "Fadnavis", "GPS Mod", "1987-08-04", "AADHAAR-88738", "Vehicle Telematics Installer", "63 Hinjewadi Phase 2, Pune", "Community_D"),
            ("P054", "Nusrat", "Jahan", "Proxy", "1992-02-28", "AADHAAR-77629", "Network Gateway Administrator", "101 DLF Cyber City, Tower B, Gurugram", "Community_D"),
            ("P055", "Govind", "Vyas", "Sat Dealer", "1979-10-16", "AADHAAR-66510", "Satellite Transceiver Dealer", "35 Fort Radio Market, Mumbai", "Community_D"),
            ("P056", "Mira", "Joshi", "Switchboard", "1986-06-03", "AADHAAR-55401", "Private Branch Exchange Tech", "72 Lamington Road Tech Hub, Mumbai", "Community_D"),
            ("P057", "Farhan", "Wani", "Storage Node", "1983-05-12", "AADHAAR-44392", "Encrypted Backup Technician", "19 Gachibowli Financial District, Hyderabad", "Community_D"),
            ("P058", "Tanvi", "Oberoi", "Rig Lead", "1990-11-23", "AADHAAR-33283", "Mobile Cellular Repeater Tech", "88 Sector 18 Commercial Hub, Noida", "Community_D"),

            # Isolated Entities (Peripheral)
            ("P059", "Sumeet", "Sharma", "Kin", "1995-02-14", "AADHAAR-22174", "Landscape Contractor", "7 Borivali West, Link Road, Mumbai", "Community_A"),
            ("P060", "Anand", "Pandey", "Bystander", "1968-10-09", "AADHAAR-11065", "Retired Postmaster", "14 Aliganj Colony, Lucknow", "Community_D"),
        ]

        persons_map = {}
        for pid, fname, lname, alias, dob, nat_id, occ, addr, comm in person_specs:
            p = Person(
                id=pid,
                first_name=fname,
                last_name=lname,
                alias=alias,
                date_of_birth=dob,
                national_id=nat_id,
                occupation=occ,
                address=addr,
                community_id=comm,
                review_status="Requires Investigator Review" if pid in ("P001", "P015", "P016", "P031", "P036") else "Under Preliminary Evaluation",
                created_at=datetime(2026, 1, 10, 8, 0, 0) + timedelta(days=int(pid[1:]))
            )
            db.add(p)
            persons_map[pid] = p

        db.commit()
        logger.info(f"Seeded {len(persons_map)} Person records.")

        # ── 4. Phones (60 Phones — Indian +91 Numbers) ────────────────────────
        phones_map = {}
        carriers = ["Reliance Jio", "Bharti Airtel", "Vodafone Idea (Vi)", "BSNL Mobile"]
        for i in range(1, 61):
            ph_id = f"PH{i:03d}"
            owner_id = f"P{i:03d}"
            num = f"+91-98200-{1000 + i:04d}"
            ph = Phone(
                id=ph_id,
                phone_number=num,
                imei=f"35{890000000000 + i}",
                imsi=f"40445{700000000 + i}",
                carrier=carriers[i % len(carriers)],
                registered_owner_id=owner_id,
                created_at=datetime(2026, 1, 15, 9, 0, 0) + timedelta(days=i % 20)
            )
            db.add(ph)
            phones_map[ph_id] = ph

        db.commit()
        logger.info(f"Seeded {len(phones_map)} Phone records.")

        # ── 5. Vehicles (35 Vehicles — Indian RTO Registrations & Models) ──────
        vehicles_map = {}
        vehicle_specs = [
            ("V001", "MH-01-AB-1001", "Toyota", "Fortuner 4x4", "Pearl White", 2023, "P001"),
            ("V002", "MH-02-CD-2002", "Mahindra", "Scorpio-N Z8L", "Deep Forest Black", 2024, "P002"),
            ("V003", "MH-03-EF-3003", "Tata", "Harrier Dark Edition", "Oberon Black", 2022, "P003"),
            ("V004", "MH-04-GH-4004", "Toyota", "Innova Crysta ZX", "Silver Metallic", 2023, "P004"),
            ("V005", "MH-46-JK-5005", "Tata", "Prima 4028 Heavy Semi", "Signal Blue", 2021, "P005"),
            ("V006", "MH-04-LM-6006", "Force", "Traveller 3350 Cargo", "Arctic White", 2022, "P008"),
            ("V007", "MH-01-NP-7007", "Mahindra", "Bolero Camper 4WD", "Desert Sand", 2023, "P007"),
            ("V008", "MH-43-RS-8008", "Ashok Leyland", "Ecomet Refrigerated", "Pure White", 2020, "P010"),
            ("V009", "MH-02-TU-9009", "BMW", "X5 xDrive30d M-Sport", "Carbon Black", 2024, "P015"),
            ("V010", "MH-01-VW-1010", "Mercedes-Benz", "E220d Exclusive", "Obsidian Black", 2023, "P016"),
            ("V011", "DL-01-CA-1111", "Audi", "A8 L Security Edition", "Mythos Black", 2024, "P017"),
            ("V012", "DL-02-CB-1212", "Land Rover", "Defender 110 HSE", "Pangea Green", 2023, "P018"),
            ("V013", "DL-03-CC-1313", "Hyundai", "Creta SX(O)", "Titan Grey", 2023, "P019"),
            ("V014", "MH-01-EV-1414", "Tata", "Nexon EV Max", "Pristine White", 2024, "P020"),
            ("V015", "DL-04-CD-1515", "Toyota", "Camry Hybrid", "Attitude Black", 2022, "P022"),
            ("V016", "HR-55-TR-1616", "Ashok Leyland", "4220 Heavy Rig 14-Wheeler", "Ruby Red", 2021, "P031"),
            ("V017", "DL-01-TR-1717", "BharatBenz", "3528C Heavy Hauler", "Polar White", 2022, "P032"),
            ("V018", "PB-10-TR-1818", "Tata", "Signa 4825 Long Haul", "Royal Blue", 2020, "P033"),
            ("V019", "UP-78-TR-1919", "Eicher", "Pro 6028 Freighter", "Steel Grey", 2023, "P034"),
            ("V020", "DL-01-TR-2020", "Mahindra", "Blazo X Heavy Truck", "Bright Silver", 2022, "P035"),
            ("V021", "WB-02-TR-2121", "Tata", "Winger Cargo Van", "Commercial White", 2023, "P036"),
            ("V022", "MH-04-TR-2222", "Force", "Urbania Executive Van", "Graphite Grey", 2022, "P037"),
            ("V023", "UP-16-TR-2323", "Maruti Suzuki", "Eeco Cargo Commercial", "Solid White", 2021, "P038"),
            ("V024", "GJ-01-TR-2424", "Mahindra", "Supro Maxi Cargo", "Jet Black", 2023, "P039"),
            ("V025", "HP-12-TR-2525", "Tata", "Yodha 4x4 Crew Cab", "Quicksilver", 2022, "P040"),
            ("V026", "KA-03-TR-2626", "Ashok Leyland", "Bada Dost i4 Van", "Aegean Blue", 2023, "P041"),
            ("V027", "KA-05-AB-2727", "Mahindra", "Thar LX 4x4 Hardtop", "Aquamarine", 2023, "P046"),
            ("V028", "TS-09-CD-2828", "Toyota", "Hilux 4x4 D-Cab", "Emotional Red", 2024, "P047"),
            ("V029", "KA-04-EF-2929", "Isuzu", "D-Max V-Cross 4WD", "Cosmic Black", 2022, "P048"),
            ("V030", "UP-16-GH-3030", "MG", "ZS EV Long Range", "Ferrite White", 2023, "P049"),
            ("V031", "KA-01-JK-3131", "Mahindra", "XUV700 AX7L AWD", "Midnight Black", 2022, "P050"),
            ("V032", "KL-07-LM-3232", "Hyundai", "Ioniq 5 EV", "Gravity Gold", 2024, "P051"),
            ("V033", "GJ-01-NP-3333", "Skoda", "Kodiaq L&K", "Lava Blue", 2023, "P052"),
            ("V034", "MH-12-RS-3434", "Volkswagen", "Tiguan Elegance", "Oryx White", 2023, "P053"),
            ("V035", "HR-26-TU-3535", "Kia", "Carnival Limousine", "Aurora Black Pearl", 2024, "P054"),
        ]
        for vid, plate, make, model, color, year, owner in vehicle_specs:
            v = Vehicle(
                id=vid,
                license_plate=plate,
                vin=f"MA3CR2F89PA{100000 + int(vid[1:])}",
                make=make,
                model=model,
                color=color,
                year=year,
                registered_owner_id=owner,
                created_at=datetime(2026, 1, 20, 10, 0, 0)
            )
            db.add(v)
            vehicles_map[vid] = v

        db.commit()
        logger.info(f"Seeded {len(vehicles_map)} Vehicle records.")

        # ── 6. Locations (30 Indian Locations) ────────────────────────────────
        locations_map = {}
        location_specs = [
            ("L001", "Jawaharlal Nehru Port Trust (JNPT) Terminal 2", "Wharf Gate 4, Nhava Sheva", "Navi Mumbai", 18.9499, 72.9515, "Major Seaport Terminal"),
            ("L002", "Dronagiri Bonded Warehouse Logistics Park 14", "Sector 3 Industrial Zone", "Navi Mumbai", 18.9100, 72.9700, "Bonded Warehouse"),
            ("L003", "Mumbai Port Trust (MbPT) Dock Basin 3", "Ballard Pier Northern Basin", "Mumbai", 18.9320, 72.8420, "Commercial Seaport Dock"),
            ("L004", "Kalamboli Container Freight Station & Holding Yard", "Terminal Road East Gate, Panvel", "Navi Mumbai", 19.0150, 73.1020, "Container Freight Station"),
            ("L005", "Tughlakabad Inland Container Depot (ICD) Rail Yard C", "Junction Track 12, Okhla Industrial Area", "New Delhi", 28.5080, 77.2950, "Inland Container Depot"),
            ("L006", "Bhiwandi Freight Transfer Hub & Logistics Park", "Mumbai-Nashik Highway Junction", "Thane", 19.2960, 73.0630, "Transit Freight Station"),
            ("L007", "Delhi-Jaipur Highway Checkpoint 4 (NH-48)", "Kherki Daula Toll Enclosure", "Gurugram", 28.4050, 76.9950, "Highway Commercial Checkpoint"),
            ("L008", "Dadri Multi-Modal Logistics Hub", "Western Dedicated Freight Corridor Way", "Greater Noida", 28.5500, 77.5600, "Multi-Modal Freight Hub"),
            ("L009", "Customs Maritime Enforcement Enclosure", "Fort Coastal Customs Enclosure", "Mumbai", 18.9280, 72.8390, "Customs Sea Gate"),
            ("L010", "Bandra-Kurla Complex (BKC) Capital Concourse", "G-Block Financial Hub Floor 18", "Mumbai", 19.0650, 72.8680, "Financial Center Complex"),
            ("L011", "Barakhamba Corporate Towers", "Connaught Place Financial Chambers Floor 14", "New Delhi", 28.6310, 77.2280, "Corporate Banking Towers"),
            ("L012", "Nariman Point Private Fiduciary Vaults", "Free Press Journal Marg Basement 2", "Mumbai", 18.9250, 72.8220, "High-Security Vaults"),
            ("L013", "Marine Drive Executive Suites", "Sundar Mahal Concourse Suite 604", "Mumbai", 18.9380, 72.8250, "Executive Suites"),
            ("L014", "Vashi APMC Agro Cold Storage Unit 9", "Turbhe MIDC Sector 19", "Navi Mumbai", 19.0720, 73.0110, "Cold Storage Complex"),
            ("L015", "Chhatrapati Shivaji Maharaj Cargo Hangar 7", "Airfield Perimeter Road Strip 3", "Mumbai", 19.0890, 72.8650, "Air Cargo Hangar"),
            ("L016", "Panvel Highway Intermodal Truckstop & Weigh Station", "Old Mumbai-Pune Highway Exit 14", "Navi Mumbai", 18.9850, 73.1180, "Weigh Station & Truck Terminal"),
            ("L017", "Gateway Wharf Private Anchorage 44", "Apollo Bunder Maritime Slip", "Mumbai", 18.9220, 72.8340, "Private Maritime Jetty"),
            ("L018", "Electronic City Secure Cyber Data Facility", "Tech Corridor Phase 1 Bldg 4", "Bengaluru", 12.8450, 77.6600, "Secure Data Center"),
            ("L019", "Lonavala Staging Transit Lot B", "Khandala Ghat Route Staging Enclosure", "Lonavala", 18.7500, 73.4000, "Mountain Highway Transit Lot"),
            ("L020", "Nhava Sheva Customs Bonded Yard D", "Port Basin Perimeter Sector D", "Navi Mumbai", 18.9400, 72.9600, "Bonded Customs Yard"),
            ("L021", "Whitefield Railway Goods Shed", "Kadugodi Industrial Area", "Bengaluru", 12.9850, 77.7550, "Railway Goods Yard"),
            ("L022", "GIFT City International Brokerage Chambers", "GIFT Tower 2 Floor 14", "Gandhinagar", 23.1600, 72.6840, "Offshore Trading Office"),
            ("L023", "Indira Gandhi International Cargo Terminal Gate 1", "Air Cargo Complex, Palam", "New Delhi", 28.5560, 77.0850, "Air Cargo Gate"),
            ("L024", "Chennai Port Trust Berth 11", "Outer Harbor Marine Basin", "Chennai", 13.0850, 80.2980, "Commercial Berth"),
            ("L025", "Kasauli Ridge Wireless Relay Station", "Upper Mall Antenna Compound", "Kasauli", 30.9010, 76.9650, "Microwave Relay Station"),
            ("L026", "Trombay Marine Bunkering Pier 3", "Pir Pau Pier Liquid Jetty", "Mumbai", 19.0050, 72.9150, "Marine Bunkering Jetty"),
            ("L027", "HITEC City Cyber Towers Concourse", "Madhapur Tech Corridor", "Hyderabad", 17.4500, 78.3800, "Tech Commerce Concourse"),
            ("L028", "Dankuni Dedicated Rail Ingress Gate 9", "Eastern Dedicated Freight Yard", "Kolkata", 22.6800, 88.2900, "Rail Ingress Gate"),
            ("L029", "Attari Integrated Checkpost (ICP) Terminal", "Wagah Border Road Transit Staging", "Amritsar", 31.6040, 74.5720, "Cross-Border Terminal"),
            ("L030", "Alang Shipyard Coastal Observation Post", "Gulf of Khambhat Watchtower Compound", "Bhavnagar", 21.4150, 72.1850, "Coastal Communications Compound"),
        ]
        for lid, name, addr, city, lat, lng, ltype in location_specs:
            loc = Location(
                id=lid,
                name=name,
                address=addr,
                city=city,
                latitude=lat,
                longitude=lng,
                location_type=ltype,
                created_at=datetime(2026, 1, 12, 10, 0, 0)
            )
            db.add(loc)
            locations_map[lid] = loc

        db.commit()
        logger.info(f"Seeded {len(locations_map)} Location records.")

        # ── 7. Organizations (20 Indian Organizations) ────────────────────────
        orgs_map = {}
        org_specs = [
            ("ORG001", "Bharat Ocean Maritime Logistics Ltd", "CIN-U63090MH2018PLC882194", "Port Freight & Stevedoring", "Wharf Gate 4, Nhava Sheva, Navi Mumbai", "P001"),
            ("ORG002", "Indus Global Trade Holdings Pvt Ltd", "CIN-U51909DL2019PTC110294", "Import/Export Trading", "15 BKC Financial Towers, Bandra East, Mumbai", "P015"),
            ("ORG003", "Chanakya Fiduciary Advisory Services", "CIN-U67190MH2020PTC773012", "Corporate Wealth Advisory", "88 Maker Chambers VI, Nariman Point, Mumbai", "P016"),
            ("ORG004", "Deccan Intermodal Freightways Ltd", "CIN-U60231KA2017PLC449102", "Heavy Rail & Overland Logistics", "150 Dankuni Freight Yard, Kolkata", "P036"),
            ("ORG005", "Garuda Armored Transit Network", "CIN-U61100DL2018PTC338291", "Armored & Secure Transport", "45 Sanjay Gandhi Transport Nagar, Delhi", "P032"),
            ("ORG006", "Vanguard CyberLink Telecom Pvt Ltd", "CIN-U64200KA2021PTC992014", "VoIP & Encrypted Cellular Systems", "404 Electronic City Phase 1, Bengaluru", "P046"),
            ("ORG007", "Sahara Commodity Investments Ltd", "CIN-U65999GJ2020PLC661029", "Resource Settlement Holding", "31 GIFT City Aspire Tower, Gandhinagar", "P017"),
            ("ORG008", "Konkan Stevedores Association", "CIN-U63032MH2016PTC554910", "Marine Terminal Operations", "118 Ballard Pier, Colaba, Mumbai", "P002"),
            ("ORG009", "Hindustan Overland Transport Co-op", "CIN-U60200HR2019NPL119284", "Commercial Trucking Fleet", "12 NH-48 Transport Nagar, Gurugram", "P031"),
            ("ORG010", "Navayuga Heavy Cranes & Cargo Hire", "CIN-U29240MH2015PTC223401", "Port Heavy Lift Equipment", "144 Belapur Industrial Belt, Navi Mumbai", "P010"),
            ("ORG011", "Bay of Bengal Shipping Lines Ltd", "CIN-U61100WB2017PLC773194", "Coastal Cargo Feeder Line", "56 Strand Road, Kolkata", "P011"),
            ("ORG012", "Kuber Private Wealth Trusteeship Ltd", "CIN-U67120DL2021PLC448201", "Fiduciary Management", "45 Golf Links Enclave, New Delhi", "P018"),
            ("ORG013", "Air Deccan Express Cargo Services", "CIN-U62200KA2018PTC991204", "Air Cargo Charter Services", "Airport Cargo Perimeter Strip 3, Mumbai", "P015"),
            ("ORG014", "Himachal Transport Syndicate", "CIN-U60221HP2016PTC330192", "Highland Heavy Logistics", "9 Baddi Industrial Foothills, HP", "P040"),
            ("ORG015", "Aryabhata RF Systems Research Lab", "CIN-U73100UP2019NPL883910", "Radio Frequency Testing", "21 Sector 62 Cyber Compound, Noida", "P049"),
            ("ORG016", "Maruti Coastal Bunkering Services Ltd", "CIN-U11201MH2020PLC552914", "Marine Fuel Logistics", "71 Oil Jetty Road, Nhava Sheva, Navi Mumbai", "P014"),
            ("ORG017", "Kapoor & Associates Corporate Legal Advisors", "CIN-U74110DL2015LLP661928", "Commercial Advisory", "99 Supreme Enclave, Mayur Vihar, New Delhi", "P023"),
            ("ORG018", "Trans-India Dedicated Rail Freightways", "CIN-U60100WB2018PLC441092", "Interstate Rail Haulage", "88 GT Road, Industrial Corridor, Ambala", "P033"),
            ("ORG019", "Trishul Hardware Systems Integration Ltd", "CIN-U72200TG2022PLC332910", "Telecom Hardware Firmware", "101 DLF Cyber City, Tower B, Gurugram", "P054"),
            ("ORG020", "Western Port Towage & Salvage Ltd", "CIN-U61200MH2016PLC221049", "Port Towage & Berthing", "8 Sassoon Docks Jetty, Colaba, Mumbai", "P012"),
        ]
        for oid, oname, reg, otype, addr, contact in org_specs:
            org = Organization(
                id=oid,
                name=oname,
                registration_number=reg,
                org_type=otype,
                registered_address=addr,
                primary_contact_person_id=contact,
                created_at=datetime(2026, 1, 15, 11, 0, 0)
            )
            db.add(org)
            orgs_map[oid] = org

        db.commit()
        logger.info(f"Seeded {len(orgs_map)} Organization records.")

        # ── 8. Bank Accounts (45 Accounts — Major Indian Banks) ───────────────
        accounts_map = {}
        banks = ["State Bank of India (SBI)", "HDFC Bank Ltd", "ICICI Bank Ltd", "Axis Bank Ltd", "Punjab National Bank", "Bank of Baroda"]
        for i in range(1, 46):
            aid = f"ACC{i:03d}"
            acc_num = f"IN-BANK-{20000 + i}"
            p_owner = f"P{i:03d}" if i <= 30 else None
            org_owner = f"ORG{(i - 30):03d}" if i > 30 and (i - 30) <= 20 else None
            b_acc = BankAccount(
                id=aid,
                account_number=acc_num,
                bank_name=banks[i % len(banks)],
                iban=f"IN91SBIN{9000000000 + i}",
                swift_code=f"SBININBB{i:02d}",
                currency="INR" if i % 4 != 0 else "USD",
                balance=round(random.uniform(500000.0, 25000000.0), 2),
                owner_person_id=p_owner,
                owner_org_id=org_owner,
                created_at=datetime(2026, 1, 18, 12, 0, 0)
            )
            db.add(b_acc)
            accounts_map[aid] = b_acc

        db.commit()
        logger.info(f"Seeded {len(accounts_map)} BankAccount records.")

        # ── 9. Cases (22 Cases — Flagship CASE-2026-001) ──────────────────────
        cases_map = {}
        case_specs = [
            ("CASE-2026-001", "Operation Sagar Dhwani", "Multi-agency intelligence inquiry regarding coordinated container anomalies, high-volume wire remittances, and unlogged commercial transport movements centered around Jawaharlal Nehru Port Trust (JNPT) Terminal.", "UNDER INVESTIGATION", "HIGH", "Chief Investigator Rajesh Verma"),
            ("CASE-2026-002", "Operation Trishul Gate", "Investigation of anomalous night-time tug movements and unrecorded vessel transfers near Mumbai Port Trust waters.", "OPEN", "HIGH", "Investigator Sunita Rao"),
            ("CASE-2026-003", "Project Western Corridor", "Cross-depot tracking of structured intermodal rail freight consignments along the Western Dedicated Freight Corridor.", "OPEN", "MEDIUM", "Analyst Priya Sharma"),
            ("CASE-2026-004", "Operation Garud Signal", "Analysis of burst-mode encrypted telecommunications near critical highway and rail junctions in NCR.", "UNDER INVESTIGATION", "HIGH", "Chief Investigator Rajesh Verma"),
            ("CASE-2026-005", "Project Offshore Vault", "Audit of layered corporate entity holdings utilizing synchronized forex wire movements through GIFT City accounts.", "OPEN", "HIGH", "Financial Analyst Ananya Sen"),
            ("CASE-2026-006", "Docket Dankuni Railhead", "Verification of high-priority cargo seals tampered between Dankuni Depot Ingress and Terminal Consignment.", "UNDER INVESTIGATION", "MEDIUM", "Investigator Vikram Rathore"),
            ("CASE-2026-007", "Operation Kherki Toll", "Surveillance of heavy commercial rig night convoys traveling unmonitored secondary state highways.", "OPEN", "LOW", "Analyst Priya Sharma"),
            ("CASE-2026-008", "Project Blue Wave", "Inquiry into coastal vessel bunkering anomalies and unrecorded fuel transfer operations off Trombay Pier.", "CLOSED", "LOW", "Investigator Sunita Rao"),
            ("CASE-2026-009", "Docket Bharat Wire", "Rapid succession transactions flagged for structuring indicators under RBI regulatory reporting thresholds.", "OPEN", "MEDIUM", "Analyst Priya Sharma"),
            ("CASE-2026-010", "Operation Iron Depot", "Asset tracing investigation into warehouse subleases in Bhiwandi linked to decommissioned corporate charters.", "UNDER INVESTIGATION", "HIGH", "Chief Investigator Rajesh Verma"),
            ("CASE-2026-011", "Project Northern Star", "Monitoring of telecommunications hardware importation through IGI Airport with unverified MAC/IMEI configurations.", "OPEN", "MEDIUM", "Investigator Vikram Rathore"),
            ("CASE-2026-012", "Docket Nhava Point", "Inquiry into customs clearance timestamp deviations for refrigerated intermodal containers at JNPT.", "OPEN", "LOW", "Analyst Priya Sharma"),
            ("CASE-2026-013", "Operation Nariman Shift", "Capital flow monitoring across shell entities sharing registered office addresses in Nariman Point and BKC.", "OPEN", "HIGH", "Financial Analyst Ananya Sen"),
            ("CASE-2026-014", "Docket Black River", "ANPR multi-point correlation of commercial vans traveling in synchronized convoy patterns across Western Express Highway.", "UNDER INVESTIGATION", "MEDIUM", "Investigator Sunita Rao"),
            ("CASE-2026-015", "Project Cipher Gate", "Investigation into unauthorized cellular repeater installations overlooking bonded freight facilities in Panvel.", "OPEN", "HIGH", "Chief Investigator Rajesh Verma"),
            ("CASE-2026-016", "Docket Sahara Wind", "Trade transaction verification for raw material shipments with discrepancy in bill of lading weights at Mundra Port.", "OPEN", "LOW", "Analyst Priya Sharma"),
            ("CASE-2026-017", "Operation Himachal Corridor", "Overland tracking of specialized refrigerated containers through Baddi industrial transit corridors.", "OPEN", "MEDIUM", "Investigator Vikram Rathore"),
            ("CASE-2026-018", "Project Deep Vault", "Corporate ownership resolution for entities utilizing offshore holding structures in foreign jurisdictions.", "UNDER INVESTIGATION", "HIGH", "Financial Analyst Ananya Sen"),
            ("CASE-2026-019", "Docket Ballard Pier", "Analysis of repeated security bypass incidents logged by automated gate systems at Mumbai Port Trust Dock 3.", "OPEN", "LOW", "Investigator Sunita Rao"),
            ("CASE-2026-020", "Operation Shadow Haul", "Cross-referencing driver logbook discrepancies against highway FASTag / ANPR toll plaza reads on NH-48.", "UNDER INVESTIGATION", "MEDIUM", "Analyst Priya Sharma"),
            ("CASE-2026-021", "Docket Falcon Crest", "Private charter aviation manifests compared with regional cash courier movement indicators at Mumbai and Delhi airports.", "OPEN", "HIGH", "Chief Investigator Rajesh Verma"),
            ("CASE-2026-022", "Project Transit Shield", "Periodic multi-agency verification review of commercial carrier safety inspection records.", "CLOSED", "LOW", "Analyst Priya Sharma"),
        ]
        for cid, title, desc, cstatus, prio, lead in case_specs:
            case = Case(
                id=cid,
                title=title,
                description=desc,
                status=cstatus,
                priority=prio,
                lead_investigator=lead,
                created_date=datetime(2026, 2, 1, 8, 0, 0)
            )
            db.add(case)
            cases_map[cid] = case

        db.commit()
        logger.info(f"Seeded {len(cases_map)} Case records.")

        # ── 10. Flagship Case CASE-2026-001 Associations ──────────────────────
        demo_case_associations = [
            # 12 Persons
            ("CASE-2026-001", "Person", "P001", "Primary Subject of Interest / Central Hub (Rajesh Sharma)"),
            ("CASE-2026-001", "Person", "P002", "Subject of Interest / Marine Dispatcher (Ananya Iyer)"),
            ("CASE-2026-001", "Person", "P003", "Subject of Interest / Freight Inspector (Vikram Malhotra)"),
            ("CASE-2026-001", "Person", "P004", "Subject of Interest / Terminal Driver (Ravi Sharma)"),
            ("CASE-2026-001", "Person", "P005", "Observed Contact / Dock Supervisor (Suresh Reddy)"),
            ("CASE-2026-001", "Person", "P006", "Observed Contact / Customs Broker (Fatima Sheikh)"),
            ("CASE-2026-001", "Person", "P007", "Observed Contact / Cargo Security (Amit Patel)"),
            ("CASE-2026-001", "Person", "P008", "Observed Contact / Fleet Coordinator (Tariq Khan)"),
            ("CASE-2026-001", "Person", "P009", "Witness / Manifest Clerk (Neha Gupta)"),
            ("CASE-2026-001", "Person", "P010", "Observed Contact / Gantry Lead (Rohan Deshmukh)"),
            ("CASE-2026-001", "Person", "P015", "Structural Bridge Entity / Commercial Liaison (Karan Singhania)"),
            ("CASE-2026-001", "Person", "P016", "Financial Network Coordinator / Community Bridge (Kavita Krishnamurthy)"),

            # 4 Vehicles
            ("CASE-2026-001", "Vehicle", "V001", "Monitored Vehicle / P001 Transport (Toyota Fortuner)"),
            ("CASE-2026-001", "Vehicle", "V002", "Monitored Vehicle / P002 Transport (Scorpio-N)"),
            ("CASE-2026-001", "Vehicle", "V003", "Monitored Vehicle / Freight Support (Tata Harrier)"),
            ("CASE-2026-001", "Vehicle", "V004", "Monitored Vehicle / P004 Terminal Runner (Innova Crysta)"),

            # 5 Locations
            ("CASE-2026-001", "Location", "L001", "Primary Focus Site / JNPT Terminal 2"),
            ("CASE-2026-001", "Location", "L002", "Secondary Focus Site / Dronagiri Bonded Warehouse 14"),
            ("CASE-2026-001", "Location", "L003", "Surveillance Point / Mumbai Port Trust Dock 3"),
            ("CASE-2026-001", "Location", "L004", "Surveillance Point / Kalamboli Container Yard"),
            ("CASE-2026-001", "Location", "L005", "Intermodal Transfer Point / Tughlakabad ICD Yard C"),

            # 6 Phones
            ("CASE-2026-001", "Phone", "PH001", "Target Mobile Identifier / P001"),
            ("CASE-2026-001", "Phone", "PH002", "Target Mobile Identifier / P002"),
            ("CASE-2026-001", "Phone", "PH003", "Monitored Terminal Phone / P003"),
            ("CASE-2026-001", "Phone", "PH004", "Monitored Courier Phone / P004"),
            ("CASE-2026-001", "Phone", "PH005", "Monitored Dock Operations / P005"),
            ("CASE-2026-001", "Phone", "PH006", "Monitored Broker Phone / P006"),

            # 2 Organizations
            ("CASE-2026-001", "Organization", "ORG001", "Bharat Ocean Maritime Logistics Ltd"),
            ("CASE-2026-001", "Organization", "ORG002", "Indus Global Trade Holdings Pvt Ltd"),
        ]

        for c_idx in range(2, 23):
            cid = f"CASE-2026-{c_idx:03d}"
            p_seed = ((c_idx * 3) % 55) + 1
            demo_case_associations.append((cid, "Person", f"P{p_seed:03d}", "Subject of Inquiry"))
            demo_case_associations.append((cid, "Person", f"P{(p_seed + 1):03d}", "Associated Contact"))
            demo_case_associations.append((cid, "Location", f"L{((c_idx % 28) + 1):03d}", "Monitored Location"))
            demo_case_associations.append((cid, "Vehicle", f"V{((c_idx % 33) + 1):03d}", "Associated Vehicle"))

        for cid, etype, eid, role in demo_case_associations:
            assoc = CaseEntityAssociation(
                case_id=cid,
                entity_type=etype,
                entity_id=eid,
                role=role,
                created_at=datetime(2026, 2, 5, 10, 0, 0)
            )
            db.add(assoc)

        db.commit()
        logger.info(f"Seeded {len(demo_case_associations)} CaseEntityAssociation records.")

        # ── 11. Activity Records: Calls, Transactions, Locations ──────────────
        logger.info("[Step 5/8] Generating consistent call records, financial transactions, surveillance events...")

        call_records = []
        financial_transactions = []
        location_events = []
        general_events = []
        graph_edge_records = []

        base_time = datetime(2026, 7, 1, 8, 0, 0)
        seen_edges = set()

        def register_edge(src_id, src_type, tgt_id, tgt_type, rel, conf, src_file, rec_id, dt):
            edge_key = f"{src_id}_{rel}_{tgt_id}"
            if edge_key not in seen_edges:
                seen_edges.add(edge_key)
                ger = GraphEdgeRecord(
                    id=edge_key,
                    source_id=src_id,
                    source_type=src_type,
                    target_id=tgt_id,
                    target_type=tgt_type,
                    relationship=rel,
                    confidence=conf,
                    source_file=src_file,
                    source_record_id=rec_id,
                    timestamp=dt
                )
                graph_edge_records.append(ger)

        # A. Call Records (180+ records)
        cdr_id_counter = 10001

        # 1. P001 Hub calls in Community A (13 targets x 5 rounds = 65 calls)
        for target_p in range(2, 15):
            for call_round in range(5):
                dt = base_time + timedelta(days=call_round * 6 + (target_p % 5), hours=9 + (call_round * 2), minutes=target_p * 3)
                cdr_id = f"CDR-{cdr_id_counter}"
                cdr_id_counter += 1
                caller_p = "P001"
                receiver_p = f"P{target_p:03d}"
                c_record = CallRecord(
                    id=cdr_id,
                    caller_person_id=caller_p,
                    receiver_person_id=receiver_p,
                    caller_phone_id="PH001",
                    receiver_phone_id=f"PH{target_p:03d}",
                    timestamp=dt,
                    duration_seconds=random.randint(45, 620),
                    cell_tower_id=f"TOWER-MUMBAI-JNPT-{1 + (target_p % 6)}",
                    source_file="CDR_2026_SYNTHETIC.csv",
                    confidence=0.99
                )
                call_records.append(c_record)
                register_edge(caller_p, "Person", receiver_p, "Person", "CALLED", 0.99, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 2. Bridge Node P015 calls between Community A and Community B (8 pairs x 4 rounds = 32 calls)
        bridge_pairs = [
            ("P015", "P001"), ("P015", "P004"), ("P015", "P008"),
            ("P015", "P016"), ("P015", "P018"), ("P015", "P020"),
            ("P016", "P015"), ("P016", "P001"),
        ]
        for src, tgt in bridge_pairs:
            for call_round in range(4):
                dt = base_time + timedelta(days=call_round * 7, hours=14, minutes=call_round * 12)
                cdr_id = f"CDR-{cdr_id_counter}"
                cdr_id_counter += 1
                c_record = CallRecord(
                    id=cdr_id,
                    caller_person_id=src,
                    receiver_person_id=tgt,
                    caller_phone_id=f"PH{int(src[1:]):03d}",
                    receiver_phone_id=f"PH{int(tgt[1:]):03d}",
                    timestamp=dt,
                    duration_seconds=random.randint(90, 780),
                    cell_tower_id="TOWER-MUMBAI-BKC-1",
                    source_file="CDR_2026_SYNTHETIC.csv",
                    confidence=0.98
                )
                call_records.append(c_record)
                register_edge(src, "Person", tgt, "Person", "CALLED", 0.98, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 3. Community B Financial Internal Calls (13 pairs x 2 rounds = 26 calls)
        for bp in range(16, 29):
            for r in range(2):
                dt = base_time + timedelta(days=(bp % 10) + (r * 12), hours=11 + r, minutes=bp * 2)
                cdr_id = f"CDR-{cdr_id_counter}"
                cdr_id_counter += 1
                c_record = CallRecord(
                    id=cdr_id,
                    caller_person_id=f"P{bp:03d}",
                    receiver_person_id=f"P{(bp + 1):03d}",
                    caller_phone_id=f"PH{bp:03d}",
                    receiver_phone_id=f"PH{(bp + 1):03d}",
                    timestamp=dt,
                    duration_seconds=random.randint(60, 420),
                    cell_tower_id="TOWER-DELHI-CP-3",
                    source_file="CDR_2026_SYNTHETIC.csv",
                    confidence=0.97
                )
                call_records.append(c_record)
                register_edge(f"P{bp:03d}", "Person", f"P{(bp + 1):03d}", "Person", "CALLED", 0.97, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 4. Community C Linear Chain Calls: P031 -> P032 -> P033 -> P034 -> P035 (4 pairs x 5 rounds = 20 calls)
        chain_nodes = ["P031", "P032", "P033", "P034", "P035"]
        for idx in range(len(chain_nodes) - 1):
            for r in range(5):
                dt = base_time + timedelta(days=r * 5 + idx, hours=10 + idx, minutes=20)
                cdr_id = f"CDR-{cdr_id_counter}"
                cdr_id_counter += 1
                c_record = CallRecord(
                    id=cdr_id,
                    caller_person_id=chain_nodes[idx],
                    receiver_person_id=chain_nodes[idx + 1],
                    caller_phone_id=f"PH{int(chain_nodes[idx][1:]):03d}",
                    receiver_phone_id=f"PH{int(chain_nodes[idx + 1][1:]):03d}",
                    timestamp=dt,
                    duration_seconds=random.randint(120, 500),
                    cell_tower_id="TOWER-HIGHWAY-GT-ROAD",
                    source_file="CDR_2026_SYNTHETIC.csv",
                    confidence=0.99
                )
                call_records.append(c_record)
                register_edge(chain_nodes[idx], "Person", chain_nodes[idx + 1], "Person", "CALLED", 0.99, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 5. Community C Dense Clique Calls (P036, P037, P038, P039 complete graph = 12 calls)
        clique_nodes = ["P036", "P037", "P038", "P039"]
        for c1 in clique_nodes:
            for c2 in clique_nodes:
                if c1 != c2:
                    dt = base_time + timedelta(days=random.randint(1, 20), hours=random.randint(8, 18))
                    cdr_id = f"CDR-{cdr_id_counter}"
                    cdr_id_counter += 1
                    c_record = CallRecord(
                        id=cdr_id,
                        caller_person_id=c1,
                        receiver_person_id=c2,
                        caller_phone_id=f"PH{int(c1[1:]):03d}",
                        receiver_phone_id=f"PH{int(c2[1:]):03d}",
                        timestamp=dt,
                        duration_seconds=random.randint(60, 300),
                        cell_tower_id="TOWER-DANKUNI-DEPOT",
                        source_file="CDR_2026_SYNTHETIC.csv",
                        confidence=0.99
                    )
                    call_records.append(c_record)
                    register_edge(c1, "Person", c2, "Person", "CALLED", 0.99, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 6. Community D Comms Technology Calls (P046-P058 x 2 rounds = 24 calls)
        for dp in range(46, 58):
            for r in range(2):
                dt = base_time + timedelta(days=(dp % 12) + (r * 10), hours=16, minutes=dp)
                cdr_id = f"CDR-{cdr_id_counter}"
                cdr_id_counter += 1
                c_record = CallRecord(
                    id=cdr_id,
                    caller_person_id=f"P{dp:03d}",
                    receiver_person_id=f"P{(dp + 1):03d}",
                    caller_phone_id=f"PH{dp:03d}",
                    receiver_phone_id=f"PH{(dp + 1):03d}",
                    timestamp=dt,
                    duration_seconds=random.randint(40, 250),
                    cell_tower_id="TOWER-BLR-ELEC-CITY",
                    source_file="CDR_2026_SYNTHETIC.csv",
                    confidence=0.96
                )
                call_records.append(c_record)
                register_edge(f"P{dp:03d}", "Person", f"P{(dp + 1):03d}", "Person", "CALLED", 0.96, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 7. Additional Operations Calls within Community A (P002, P004, P006, P008 = 16 calls)
        extra_pairs = [
            ("P002", "P004"), ("P004", "P002"),
            ("P002", "P006"), ("P006", "P002"),
            ("P003", "P005"), ("P005", "P007"),
            ("P004", "P008"), ("P008", "P010"),
        ]
        for ep1, ep2 in extra_pairs:
            for r in range(2):
                dt = base_time + timedelta(days=r * 9 + random.randint(1, 4), hours=8 + r * 3)
                cdr_id = f"CDR-{cdr_id_counter}"
                cdr_id_counter += 1
                c_record = CallRecord(
                    id=cdr_id,
                    caller_person_id=ep1,
                    receiver_person_id=ep2,
                    caller_phone_id=f"PH{int(ep1[1:]):03d}",
                    receiver_phone_id=f"PH{int(ep2[1:]):03d}",
                    timestamp=dt,
                    duration_seconds=random.randint(50, 320),
                    cell_tower_id="TOWER-JNPT-GATE4",
                    source_file="CDR_2026_SYNTHETIC.csv",
                    confidence=0.98
                )
                call_records.append(c_record)
                register_edge(ep1, "Person", ep2, "Person", "CALLED", 0.98, "CDR_2026_SYNTHETIC.csv", cdr_id, dt)

        # 8. Phone ownership edges
        for ph_id, ph_obj in phones_map.items():
            if ph_obj.registered_owner_id:
                register_edge(ph_obj.registered_owner_id, "Person", ph_id, "Phone", "OWNED", 1.0, "PHONE_REGISTRY_2026.csv", ph_id, base_time)

        db.add_all(call_records)
        db.commit()
        logger.info(f"Seeded {len(call_records)} CallRecord entries.")

        # B. Financial Transactions (120+ records)
        tx_id_counter = 20001
        tx_pairs = [
            ("ACC001", "ACC002", "P001", "P002", 485000.0, "RTGS Wire Remittance"),
            ("ACC002", "ACC004", "P002", "P004", 348000.0, "IMPS Inter-Bank Transfer"),
            ("ACC004", "ACC001", "P004", "P001", 125000.0, "NEFT Commercial Settlement"),
            ("ACC001", "ACC003", "P001", "P003", 220000.0, "Consultancy Disbursement"),
            ("ACC001", "ACC005", "P001", "P005", 185000.0, "Dock Operations Retainer"),
            ("ACC001", "ACC015", "P001", "P015", 950000.0, "Commercial Trade Advance"),  # Bridge transfer
            ("ACC015", "ACC016", "P015", "P016", 920000.0, "Corporate Equity Placement"),  # Bridge to Comm B
            ("ACC016", "ACC018", "P016", "P018", 850000.0, "Trust Asset Allocation"),
            ("ACC016", "ACC020", "P016", "P020", 640000.0, "Fiduciary Arbitrage"),
            ("ACC018", "ACC022", "P018", "P022", 720000.0, "Holding Company Dividend"),
            ("ACC020", "ACC024", "P020", "P024", 510000.0, "Escrow Advance"),
            ("ACC001", "ACC031", "P001", "P031", 160000.0, "Freight Advance"),         # to Comm C chain
            ("ACC031", "ACC032", "P031", "P032", 152000.0, "Interstate Relay Settlement"),
            ("ACC032", "ACC033", "P032", "P033", 145000.0, "Transit Waypoint Fee"),
            ("ACC033", "ACC034", "P033", "P034", 138000.0, "Regional Haulage Fee"),
            ("ACC034", "ACC035", "P034", "P035", 130000.0, "Consignment Delivery"),
            ("ACC002", "ACC006", "P002", "P006", 112000.0, "Customs Brokerage Retainer"),
            ("ACC004", "ACC008", "P004", "P008", 98000.0, "Fleet Retainer"),
        ]

        for sender_acc, rec_acc, s_person, r_person, amount, txtype in tx_pairs:
            for rep in range(6):
                dt = base_time + timedelta(days=rep * 7 + random.randint(1, 4), hours=random.randint(9, 16))
                tx_id = f"TX-{tx_id_counter}"
                tx_id_counter += 1
                fin_tx = FinancialTransaction(
                    id=tx_id,
                    sender_account_id=sender_acc,
                    receiver_account_id=rec_acc,
                    sender_person_id=s_person,
                    receiver_person_id=r_person,
                    amount=amount + (rep * 4500.0),
                    currency="INR",
                    timestamp=dt,
                    transaction_type=txtype,
                    source_file="FIN_TX_2026_SYNTHETIC.csv",
                    confidence=0.98
                )
                financial_transactions.append(fin_tx)
                register_edge(s_person, "Person", r_person, "Person", "TRANSFERRED", 0.98, "FIN_TX_2026_SYNTHETIC.csv", tx_id, dt)
                register_edge(sender_acc, "Account", rec_acc, "Account", "TRANSFERRED", 0.98, "FIN_TX_2026_SYNTHETIC.csv", tx_id, dt)

        for ca in range(25, 45):
            for r in range(2):
                dt = base_time + timedelta(days=(ca % 12) * 2 + (r * 15), hours=14, minutes=ca)
                tx_id = f"TX-{tx_id_counter}"
                tx_id_counter += 1
                fin_tx = FinancialTransaction(
                    id=tx_id,
                    sender_account_id=f"ACC{ca:03d}",
                    receiver_account_id=f"ACC{(ca + 1):03d}",
                    sender_person_id=None,
                    receiver_person_id=None,
                    amount=round(random.uniform(250000.0, 1500000.0), 2),
                    currency="INR",
                    timestamp=dt,
                    transaction_type="Corporate Clearing Transfer",
                    source_file="FIN_TX_2026_SYNTHETIC.csv",
                    confidence=0.96
                )
                financial_transactions.append(fin_tx)
                register_edge(f"ACC{ca:03d}", "Account", f"ACC{(ca + 1):03d}", "Account", "TRANSFERRED", 0.96, "FIN_TX_2026_SYNTHETIC.csv", tx_id, dt)

        for aid, acc in accounts_map.items():
            if acc.owner_person_id:
                register_edge(acc.owner_person_id, "Person", aid, "Account", "OWNED", 1.0, "BANK_REGISTRY_2026.csv", aid, base_time)
            if acc.owner_org_id:
                register_edge(acc.owner_org_id, "Organization", aid, "Account", "OWNED", 1.0, "BANK_REGISTRY_2026.csv", aid, base_time)

        db.add_all(financial_transactions)
        db.commit()
        logger.info(f"Seeded {len(financial_transactions)} FinancialTransaction entries.")

        # C. Location & Surveillance Events (120+ records)
        surv_id_counter = 30001
        surv_plans = [
            ("P001", "V001", "L001", "FASTag / ANPR Read", "Logged entering JNPT Terminal 2 Gate 4 at 08:30 UTC"),
            ("P004", "V004", "L001", "FASTag / ANPR Read", "Ravi Sharma driving Innova Crysta into JNPT Terminal 2"),
            ("P002", "V002", "L005", "CCTV Surveillance", "Ananya Iyer meeting Ravi Sharma at Tughlakabad ICD Yard C"),
            ("P004", "V004", "L005", "CCTV Surveillance", "Vehicle V004 stationary at Tughlakabad ICD Yard C"),
            ("P003", "V003", "L002", "Customs Inspection Log", "Vikram Malhotra conducting inspection at Dronagiri Bonded Warehouse 14"),
            ("P005", None, "L001", "Biometric Access Swipe", "Dock Supervisor Suresh Reddy logged at JNPT Berth 4"),
            ("P007", "V007", "L001", "Perimeter Patrol", "Amit Patel on perimeter security patrol at Nhava Sheva"),
            ("P008", "V006", "L004", "FASTag / ANPR Read", "Force Traveller Cargo entering Kalamboli Holding Yard"),
            ("P010", "V008", "L003", "Heavy Machinery Log", "Rohan Deshmukh operating gantry at Mumbai Port Trust Basin 3"),
            ("P015", "V009", "L010", "CCTV Surveillance", "Karan Singhania entering BKC Capital Concourse"),
            ("P016", "V010", "L010", "CCTV Surveillance", "Kavita Krishnamurthy meeting Karan Singhania at Floor 18"),
            ("P015", "V009", "L001", "FASTag / ANPR Read", "Karan Singhania observed visiting JNPT Terminal 2"),
        ]

        for p_id, v_id, l_id, etype, notes in surv_plans:
            for rep in range(4):
                dt = base_time + timedelta(days=rep * 8 + random.randint(0, 3), hours=random.randint(7, 19))
                surv_id = f"SURV-{surv_id_counter}"
                surv_id_counter += 1
                le = LocationEvent(
                    id=surv_id,
                    person_id=p_id,
                    vehicle_id=v_id,
                    location_id=l_id,
                    timestamp=dt,
                    event_type=etype,
                    source_file="SURVEILLANCE_2026_SYNTHETIC.csv",
                    confidence=0.95,
                    notes=notes
                )
                location_events.append(le)
                if p_id:
                    register_edge(p_id, "Person", l_id, "Location", "VISITED", 0.95, "SURVEILLANCE_2026_SYNTHETIC.csv", surv_id, dt)
                if v_id:
                    register_edge(v_id, "Vehicle", l_id, "Location", "LOCATED_AT", 0.95, "SURVEILLANCE_2026_SYNTHETIC.csv", surv_id, dt)
                if p_id and v_id:
                    register_edge(p_id, "Person", v_id, "Vehicle", "USED", 0.95, "SURVEILLANCE_2026_SYNTHETIC.csv", surv_id, dt)

        for i in range(1, 80):
            p_cand = f"P{((i % 55) + 1):03d}"
            v_cand = f"V{((i % 34) + 1):03d}" if i % 2 == 0 else None
            l_cand = f"L{((i % 29) + 1):03d}"
            dt = base_time + timedelta(days=(i % 25), hours=(i % 12) + 7, minutes=i % 60)
            surv_id = f"SURV-{surv_id_counter}"
            surv_id_counter += 1
            le = LocationEvent(
                id=surv_id,
                person_id=p_cand,
                vehicle_id=v_cand,
                location_id=l_cand,
                timestamp=dt,
                event_type="FASTag Automated Toll Read" if v_cand else "Cellular Sector Tower Capture",
                source_file="SURVEILLANCE_2026_SYNTHETIC.csv",
                confidence=0.93,
                notes=f"Automated intelligence capture logged for identifier at {locations_map[l_cand].name}"
            )
            location_events.append(le)
            register_edge(p_cand, "Person", l_cand, "Location", "VISITED", 0.93, "SURVEILLANCE_2026_SYNTHETIC.csv", surv_id, dt)
            if v_cand:
                register_edge(v_cand, "Vehicle", l_cand, "Location", "LOCATED_AT", 0.93, "SURVEILLANCE_2026_SYNTHETIC.csv", surv_id, dt)
                register_edge(p_cand, "Person", v_cand, "Vehicle", "USED", 0.93, "SURVEILLANCE_2026_SYNTHETIC.csv", surv_id, dt)

        for vid, vobj in vehicles_map.items():
            if vobj.registered_owner_id:
                register_edge(vobj.registered_owner_id, "Person", vid, "Vehicle", "OWNED", 1.0, "VEHICLE_REGISTRY_2026.csv", vid, base_time)

        for oid, oobj in orgs_map.items():
            if oobj.primary_contact_person_id:
                register_edge(oobj.primary_contact_person_id, "Person", oid, "Organization", "WORKED_FOR", 0.95, "CORP_REGISTRY_2026.csv", oid, base_time)

        register_edge("P002", "Person", "P004", "Person", "MET", 0.95, "SURVEILLANCE_2026_SYNTHETIC.csv", "SURV-30003", base_time + timedelta(days=2, hours=11))
        register_edge("P015", "Person", "P016", "Person", "MET", 0.96, "SURVEILLANCE_2026_SYNTHETIC.csv", "SURV-30010", base_time + timedelta(days=4, hours=15))

        db.add_all(location_events)
        db.commit()
        logger.info(f"Seeded {len(location_events)} LocationEvent entries.")

        # D. General Events / Timeline (110+ records)
        evt_id_counter = 40001
        event_titles = [
            ("Unscheduled Cargo Offload Observed", "Container vessel MV Bharat Pride berthed at JNPT Terminal 2 without customs declaration.", "L001", "CASE-2026-001", "P001"),
            ("Night Freight Dispatch Departure", "Convoy of three heavy rigs departed Nhava Sheva toward Tughlakabad ICD.", "L001", "CASE-2026-001", "P004"),
            ("Cross-Dock Ingress Verification", "High-priority consignment transferred to Central Rail Depot in Tughlakabad.", "L005", "CASE-2026-001", "P002"),
            ("High-Volume Wire Transfer Executed", "Commercial account released funds of Rs 95,00,000 via RTGS to offshore-linked corporate entity.", "L010", "CASE-2026-001", "P015"),
            ("Corporate Charter Modification Filed", "Indus Global Trade Holdings updated registered directors in ROC Mumbai registry.", "L010", "CASE-2026-001", "P016"),
            ("Customs Verification Seal Audited", "Discrepancy noted on Container #CONCOR-99214 at JNPT Gate 4.", "L001", "CASE-2026-001", "P003"),
            ("Bonded Facility Ingress Recorded", "Access card swipe logged at Dronagiri Warehouse outside normal operational shift.", "L002", "CASE-2026-001", "P005"),
            ("Encrypted Handshake Anomaly Detected", "Burst-mode transmission detected by coastal monitoring station near Alang.", "L030", "CASE-2026-004", "P046"),
            ("Interstate Weight Exemption Claimed", "Commercial carrier bypass logged at Kherki Daula Toll Checkpoint.", "L007", "CASE-2026-007", "P031"),
            ("Vessel Refueling Timestamp Mismatch", "Bunker fuel log deviates from Trombay terminal automated meter by 4,200 liters.", "L026", "CASE-2026-008", "P014"),
        ]

        for title, desc, l_id, c_id, p_id in event_titles:
            for rep in range(4):
                dt = base_time + timedelta(days=rep * 11 + random.randint(1, 4), hours=random.randint(6, 21))
                evt_id = f"EVT-{evt_id_counter}"
                evt_id_counter += 1
                ge = GeneralEvent(
                    id=evt_id,
                    title=f"{title} (Seq {rep + 1})",
                    description=desc,
                    timestamp=dt,
                    location_id=l_id,
                    case_id=c_id,
                    primary_person_id=p_id,
                    source_file="INCIDENT_REPORTS_2026.json"
                )
                general_events.append(ge)
                register_edge(evt_id, "Event", c_id, "Case", "PART_OF_CASE", 1.0, "INCIDENT_REPORTS_2026.json", evt_id, dt)
                register_edge(p_id, "Person", c_id, "Case", "ASSOCIATED_WITH", 0.95, "INCIDENT_REPORTS_2026.json", evt_id, dt)

        for i in range(1, 76):
            c_target = f"CASE-2026-{((i % 21) + 2):03d}"
            p_target = f"P{((i % 55) + 1):03d}"
            l_target = f"L{((i % 28) + 1):03d}"
            dt = base_time + timedelta(days=(i % 30), hours=(i % 14) + 6)
            evt_id = f"EVT-{evt_id_counter}"
            evt_id_counter += 1
            ge = GeneralEvent(
                id=evt_id,
                title=f"Field Surveillance Activity Log {evt_id}",
                description=f"Automated intelligence corroboration report cross-referenced with {c_target}.",
                timestamp=dt,
                location_id=l_target,
                case_id=c_target,
                primary_person_id=p_target,
                source_file="INCIDENT_REPORTS_2026.json"
            )
            general_events.append(ge)
            register_edge(evt_id, "Event", c_target, "Case", "PART_OF_CASE", 0.95, "INCIDENT_REPORTS_2026.json", evt_id, dt)
            register_edge(p_target, "Person", c_target, "Case", "ASSOCIATED_WITH", 0.90, "INCIDENT_REPORTS_2026.json", evt_id, dt)

        db.add_all(general_events)
        db.commit()
        logger.info(f"Seeded {len(general_events)} GeneralEvent entries.")

        # E. Commit GraphEdgeRecords
        db.add_all(graph_edge_records)
        db.commit()
        logger.info(f"Seeded {len(graph_edge_records)} GraphEdgeRecord entries.")

        # ── 12. Populate Neo4j / NetworkX Graph Client ────────────────────────
        logger.info("[Step 6/8] Syncing nodes and edges into Graph Engine (Neo4j / NetworkX)...")

        for p in persons_map.values():
            graph_client.add_node(p.id, "Person", {"name": f"{p.first_name} {p.last_name}", "alias": p.alias or "", "community_id": p.community_id, "type": "Person"})
        for ph in phones_map.values():
            graph_client.add_node(ph.id, "Phone", {"name": ph.phone_number, "carrier": ph.carrier or "", "type": "Phone"})
        for v in vehicles_map.values():
            graph_client.add_node(v.id, "Vehicle", {"name": f"{v.make} {v.model} ({v.license_plate})", "plate": v.license_plate, "type": "Vehicle"})
        for l in locations_map.values():
            graph_client.add_node(l.id, "Location", {"name": l.name, "city": l.city or "", "type": "Location"})
        for o in orgs_map.values():
            graph_client.add_node(o.id, "Organization", {"name": o.name, "org_type": o.org_type or "", "type": "Organization"})
        for a in accounts_map.values():
            graph_client.add_node(a.id, "Account", {"name": f"{a.bank_name} ({a.account_number})", "bank": a.bank_name, "type": "Account"})
        for c in cases_map.values():
            graph_client.add_node(c.id, "Case", {"name": c.title, "status": c.status, "priority": c.priority, "type": "Case"})
        for ge in general_events:
            graph_client.add_node(ge.id, "Event", {"name": ge.title, "type": "Event"})

        for ger in graph_edge_records:
            graph_client.add_edge(
                ger.source_id,
                ger.target_id,
                ger.relationship,
                {
                    "id": ger.id,
                    "confidence": ger.confidence,
                    "source_file": ger.source_file,
                    "source_record_id": ger.source_record_id or "",
                    "timestamp": str(ger.timestamp) if ger.timestamp else ""
                }
            )

        logger.info(f"Graph synchronized: {len(graph_client.nx_graph.nodes)} nodes, {len(graph_client.nx_graph.edges)} edges.")

        # ── 13. Graph Analytics (Centralities & Community Detection) ───────────
        logger.info("[Step 7/8] Computing NetworkX Graph Analytics (Centrality, PageRank, Louvain Communities)...")
        analytics = get_graph_analytics()
        centrality_results = analytics.compute_centralities()
        communities_result = analytics.detect_communities()

        for p in db.query(Person).all():
            scores = centrality_results.get(p.id)
            if scores:
                p.degree_centrality = scores.get("degree_centrality", 0.0)
                p.betweenness_centrality = scores.get("betweenness_centrality", 0.0)
                p.pagerank = scores.get("pagerank", 0.0)
                p.activity_score = scores.get("activity_score", 0.0)
                p.network_importance = scores.get("network_importance", 0.05)

        db.commit()
        logger.info("Updated Person entities with calculated network centrality and importance metrics.")

        # ── 14. Anomaly Detection & Intelligence Alerts (35+ Alerts) ───────────
        logger.info("[Step 8/8] Running Anomaly Detection and generating Intelligence Alerts...")
        alerts_list = [
            Alert(
                id="ALT-001",
                entity_type="Person",
                entity_id="P001",
                case_id="CASE-2026-001",
                alert_type="High Network Hub Centrality",
                severity="HIGH",
                confidence=0.96,
                status="UNDER REVIEW",
                explanation="Observed disproportionate connection density (degree centrality > 0.45). Entity connects to 14 distinct cluster nodes across operational shifts at JNPT.",
                source_evidence_id="CDR_ANALYSIS_ENGINE",
                created_at=datetime(2026, 8, 1, 9, 30, 0)
            ),
            Alert(
                id="ALT-002",
                entity_type="Person",
                entity_id="P015",
                case_id="CASE-2026-001",
                alert_type="Cross-Community Structural Bridge Activity",
                severity="HIGH",
                confidence=0.94,
                explanation="Entity exhibits high betweenness centrality (0.38) and coordinates communications and financial movements between Mumbai Port Logistics and GIFT City Corporate clusters.",
                source_evidence_id="TOPOLOGY_MONITOR",
                created_at=datetime(2026, 8, 2, 11, 15, 0)
            ),
            Alert(
                id="ALT-003",
                entity_type="Account",
                entity_id="ACC015",
                case_id="CASE-2026-001",
                alert_type="Rapid High-Volume Structured Transfer",
                severity="HIGH",
                confidence=0.92,
                explanation="Detected cumulative transfer of Rs 1,87,00,000 across 48 hours traversing intermediate corporate escrow account without declared commercial bill of entry.",
                source_evidence_id="FINANCIAL_INTELLIGENCE_UNIT",
                created_at=datetime(2026, 8, 3, 14, 0, 0)
            ),
            Alert(
                id="ALT-004",
                entity_type="Vehicle",
                entity_id="V004",
                case_id="CASE-2026-001",
                alert_type="Unusual Surveillance Co-Location Pattern",
                severity="MEDIUM",
                confidence=0.89,
                explanation="Automated FASTag readings registered vehicle V004 at Tughlakabad ICD within anomalous timeline of vessel offload at JNPT Gate 4.",
                source_evidence_id="ANPR_CORRELATOR",
                created_at=datetime(2026, 8, 4, 16, 45, 0)
            ),
            Alert(
                id="ALT-005",
                entity_type="Location",
                entity_id="L001",
                case_id="CASE-2026-001",
                alert_type="Elevated Activity Density Anomaly",
                severity="MEDIUM",
                confidence=0.88,
                explanation="JNPT Terminal 2 logged 3.4x baseline nocturnal transport entries over 72-hour observation window during scheduled maintenance downtime.",
                source_evidence_id="TERMINAL_SENSOR_SUITE",
                created_at=datetime(2026, 8, 5, 8, 20, 0)
            ),
            Alert(
                id="ALT-006",
                entity_type="Person",
                entity_id="P002",
                case_id="CASE-2026-001",
                alert_type="Synchronized Multi-Identifier Contact Pattern",
                severity="MEDIUM",
                confidence=0.85,
                explanation="Observed sequential communication relay to P004 and P001 within 180 seconds of container arrival confirmation.",
                source_evidence_id="CDR_ANALYSIS_ENGINE",
                created_at=datetime(2026, 8, 6, 12, 10, 0)
            ),
            Alert(
                id="ALT-007",
                entity_type="Person",
                entity_id="P016",
                case_id="CASE-2026-001",
                alert_type="Offshore Escrow Structuring Indicator",
                severity="HIGH",
                confidence=0.91,
                explanation="Multiple outgoing transfers structured just below commercial regulatory reporting requirements to corporate entities.",
                source_evidence_id="FINANCIAL_INTELLIGENCE_UNIT",
                created_at=datetime(2026, 8, 7, 15, 30, 0)
            ),
            Alert(
                id="ALT-008",
                entity_type="Person",
                entity_id="P031",
                case_id="CASE-2026-003",
                alert_type="Linear Chain Ingress Anomaly",
                severity="MEDIUM",
                confidence=0.87,
                explanation="Sequential relay initiated via P031 to P035 with fixed 24-hour staging intervals across intermediate Dedicated Freight Corridor depots.",
                source_evidence_id="DEPOT_MONITOR",
                created_at=datetime(2026, 8, 8, 9, 0, 0)
            ),
            Alert(
                id="ALT-009",
                entity_type="Person",
                entity_id="P036",
                case_id="CASE-2026-003",
                alert_type="Dense Cluster High Inter-connectivity",
                severity="LOW",
                confidence=0.82,
                explanation="Nodes P036, P037, P038, P039 maintain mutual communication density exceeding 0.90, forming a synchronized operational cell in Dankuni.",
                source_evidence_id="TOPOLOGY_MONITOR",
                created_at=datetime(2026, 8, 9, 10, 30, 0)
            ),
            Alert(
                id="ALT-010",
                entity_type="Person",
                entity_id="P046",
                case_id="CASE-2026-004",
                alert_type="Burst Encrypted Transmission Indicator",
                severity="HIGH",
                confidence=0.93,
                explanation="Detection of high-entropy telecommunications burst coincident with terminal perimeter logistics movements in Electronic City.",
                source_evidence_id="SPECTRUM_MONITOR",
                created_at=datetime(2026, 8, 10, 14, 20, 0)
            ),
        ]

        alert_types_pool = [
            ("Unusual Call Volume Surge", "CDR_ANALYSIS_ENGINE", "MEDIUM", "Observed sudden 4.2x spike in telecom transactions compared to rolling 30-day baseline."),
            ("Repeated Unregistered Depot Visit", "SURVEILLANCE_ANPR", "LOW", "Vehicle license plate detected at industrial siding location with no registered delivery order."),
            ("Sequential Cash Influx", "FINANCIAL_INTELLIGENCE", "MEDIUM", "Multiple account deposits registered across disparate regional branches within compressed 6-hour window."),
            ("Foreign SIM Roaming Indicator", "CELLULAR_INTERCEPT", "LOW", "Identifier activated utilizing foreign carrier IMSI profile on local infrastructure."),
            ("Cross-Cluster Relay Linkage", "TOPOLOGY_MONITOR", "MEDIUM", "Entity establishes novel communication link bridging two previously isolated communities."),
            ("Asset Re-registration Flag", "CORP_REGISTRY", "LOW", "Commercial vehicle registration transferred between related entities without documented financial exchange.")
        ]

        alert_id_counter = 11
        for i in range(1, 27):
            p_target = f"P{((i * 2) % 55) + 3:03d}"
            c_target = f"CASE-2026-{((i % 20) + 1):03d}"
            atype, asrc, asev, aexp = alert_types_pool[i % len(alert_types_pool)]
            dt = base_time + timedelta(days=20 + i, hours=(i % 12) + 8)
            alt = Alert(
                id=f"ALT-{alert_id_counter:03d}",
                entity_type="Person",
                entity_id=p_target,
                case_id=c_target,
                alert_type=atype,
                severity=asev,
                confidence=round(random.uniform(0.78, 0.94), 2),
                status="NEW" if i % 2 == 0 else "UNDER REVIEW",
                explanation=f"{aexp} (Referenced entity: {p_target} in docket {c_target}).",
                source_evidence_id=asrc,
                created_at=dt
            )
            alerts_list.append(alt)
            alert_id_counter += 1

        db.add_all(alerts_list)
        db.commit()
        logger.info(f"Seeded {len(alerts_list)} Alert records.")

        # ── 15. Audit Logs & Sample Report Record ──────────────────────────────
        sample_audit_logs = [
            AuditLog(timestamp=datetime(2026, 8, 15, 8, 30, 0), username="investigator", role="INVESTIGATOR", action="LOGIN", resource="AUTH_SERVICE", status="SUCCESS", ip_address="127.0.0.1", details="Investigator session initiated."),
            AuditLog(timestamp=datetime(2026, 8, 15, 8, 32, 0), username="investigator", role="INVESTIGATOR", action="CASE_VIEW", resource="Case:CASE-2026-001", status="SUCCESS", ip_address="127.0.0.1", details="Opened flagship docket Operation Sagar Dhwani."),
            AuditLog(timestamp=datetime(2026, 8, 15, 8, 35, 0), username="investigator", role="INVESTIGATOR", action="GRAPH_QUERY", resource="Person:P001", status="SUCCESS", ip_address="127.0.0.1", details="Extracted 2-hop neighborhood ego-net for Rajesh Sharma."),
            AuditLog(timestamp=datetime(2026, 8, 15, 8, 40, 0), username="investigator", role="INVESTIGATOR", action="ANALYTICS_EXECUTE", resource="COMMUNITY_DETECTION", status="SUCCESS", ip_address="127.0.0.1", details="Executed Louvain modularity clustering over full knowledge graph."),
            AuditLog(timestamp=datetime(2026, 8, 15, 8, 45, 0), username="investigator", role="INVESTIGATOR", action="REPORT_GENERATE", resource="Report:REP-2026-001", status="SUCCESS", ip_address="127.0.0.1", details="Compiled preliminary decision-support dossier for CASE-2026-001."),
        ]
        db.add_all(sample_audit_logs)

        sample_report = ReportRecord(
            id="REP-2026-001",
            case_id="CASE-2026-001",
            entity_id="P001",
            title="Preliminary Network Intelligence Briefing — Operation Sagar Dhwani",
            generated_by="investigator",
            generated_at=datetime(2026, 8, 15, 9, 0, 0),
            content_json={
                "case_id": "CASE-2026-001",
                "title": "Operation Sagar Dhwani Intelligence Summary",
                "disclaimer": "DEMO ENVIRONMENT — SYNTHETIC DATA. Decision-support summary only.",
                "lead_investigator": "Chief Investigator Rajesh Verma",
                "central_nodes": ["P001", "P015", "P016"],
                "total_entities_analyzed": 28,
                "key_findings": [
                    "Entity P001 (Rajesh Sharma) demonstrates significant local degree centrality within the Mumbai port logistics cluster.",
                    "Entity P015 (Karan Singhania) serves as an observed structural bridge linking logistics operations with corporate financial identifiers in BKC.",
                    "Structured RTGS transfers in excess of baseline thresholds warrant continued investigator verification."
                ]
            }
        )
        db.add(sample_report)
        db.commit()

        # ── 16. Final Verification Summary ────────────────────────────────────
        persons_cnt = db.query(Person).count()
        phones_cnt = db.query(Phone).count()
        vehicles_cnt = db.query(Vehicle).count()
        locations_cnt = db.query(Location).count()
        orgs_cnt = db.query(Organization).count()
        accounts_cnt = db.query(BankAccount).count()
        cases_cnt = db.query(Case).count()
        calls_cnt = db.query(CallRecord).count()
        tx_cnt = db.query(FinancialTransaction).count()
        surv_cnt = db.query(LocationEvent).count()
        events_cnt = db.query(GeneralEvent).count()
        alerts_cnt = db.query(Alert).count()
        edges_cnt = db.query(GraphEdgeRecord).count()

        logger.info("=" * 65)
        logger.info("SYNTHETIC SEED (INDIAN) COMPLETED — ROW COUNT VERIFICATION")
        logger.info("=" * 65)
        logger.info(f"Persons:                {persons_cnt:<6} (Minimum required: >= 50)  [{'PASS' if persons_cnt >= 50 else 'FAIL'}]")
        logger.info(f"Phones:                 {phones_cnt:<6} (Minimum required: >= 50)  [{'PASS' if phones_cnt >= 50 else 'FAIL'}]")
        logger.info(f"Vehicles:               {vehicles_cnt:<6} (Minimum required: >= 30)  [{'PASS' if vehicles_cnt >= 30 else 'FAIL'}]")
        logger.info(f"Locations:              {locations_cnt:<6} (Minimum required: >= 25)  [{'PASS' if locations_cnt >= 25 else 'FAIL'}]")
        logger.info(f"Organizations:          {orgs_cnt:<6} (Minimum required: >= 15)  [{'PASS' if orgs_cnt >= 15 else 'FAIL'}]")
        logger.info(f"Bank Accounts:          {accounts_cnt:<6} (Minimum required: >= 40)  [{'PASS' if accounts_cnt >= 40 else 'FAIL'}]")
        logger.info(f"Cases:                  {cases_cnt:<6} (Minimum required: >= 20)  [{'PASS' if cases_cnt >= 20 else 'FAIL'}]")
        logger.info(f"Call Records:           {calls_cnt:<6} (Minimum required: >= 150) [{'PASS' if calls_cnt >= 150 else 'FAIL'}]")
        logger.info(f"Financial Transactions: {tx_cnt:<6} (Minimum required: >= 100) [{'PASS' if tx_cnt >= 100 else 'FAIL'}]")
        logger.info(f"Surveillance Events:    {surv_cnt:<6} (Minimum required: >= 100) [{'PASS' if surv_cnt >= 100 else 'FAIL'}]")
        logger.info(f"General Events:         {events_cnt:<6} (Minimum required: >= 100) [{'PASS' if events_cnt >= 100 else 'FAIL'}]")
        logger.info(f"Alerts:                 {alerts_cnt:<6} (Minimum required: >= 30)  [{'PASS' if alerts_cnt >= 30 else 'FAIL'}]")
        logger.info(f"Graph Relationships:    {edges_cnt:<6} (Minimum required: >= 300) [{'PASS' if edges_cnt >= 300 else 'FAIL'}]")
        logger.info("=" * 65)

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
