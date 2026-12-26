# 🌐 AI-Powered Criminal Network Analysis System (MVP)

> **⚠️ DEMO ENVIRONMENT — 100% SYNTHETIC & FICTIONAL DATA ONLY**  
> This platform is an **investigative decision-support system**. It assists analysts and qualified investigators in organizing, visualizing, and discovering patterns in complex multi-source intelligence data.  
> **Ethical Principle:** It **never** determines guilt, computes "criminal probabilities," or labels persons as criminals. All findings require independent human verification.

---

## 📋 Table of Contents

1. [System Overview](#-system-overview)
2. [Architecture](#-architecture)
3. [Core Features (Phases 1–14)](#-core-features-phases-114)
4. [Technology Stack](#-technology-stack)
5. [Directory & Folder Structure](#-directory--folder-structure)
6. [Prerequisites & Environment Setup](#-prerequisites--environment-setup)
7. [Running with Docker Compose](#-running-with-docker-compose)
8. [Running Manually (Local Development)](#-running-manually-local-development)
9. [Database Initialization & Seeding](#-database-initialization--seeding)
10. [Demo Credentials & Role-Based Access Control (RBAC)](#-demo-credentials--role-based-access-control-rbac)
11. [End-to-End Demonstration Walkthrough](#-end-to-end-demonstration-walkthrough)
12. [API Reference](#-api-reference)
13. [AI & Graph-RAG Configuration](#-ai--graph-rag-configuration)
14. [Testing & Verification Suites](#-testing--verification-suites)
15. [Troubleshooting & FAQ](#-troubleshooting--faq)

---

## 🎯 System Overview

The **AI-Powered Criminal Network Analysis System** ingests, resolves, correlates, and analyzes complex multi-modal intelligence datasets:
- **Entities:** Persons of Interest, Registered Vehicles, Monitored Locations, Shell Organizations, Bank Accounts, Mobile Phones, and Investigative Cases.
- **Activities & Events:** Call Detail Records (CDRs), Financial Wire Transfers, Surveillance Sightings, Border Movements, and Operational Milestones.
- **Analytics:** Network Centrality Metrics (Degree, Betweenness, PageRank), Louvain Community Clustering, Isolation Forest Anomaly Detection, Rule-Based Alerts, and Concrete Evidence Provenance.
- **Grounded AI:** Graph-RAG Assistant answering natural language queries strictly using corroborated database facts, and 10-section Intelligence Report Generation with ReportLab PDF and JSON exports.

---

## 🏛 Architecture

The system uses a resilient **dual-database architecture** with seamless zero-downtime local fallbacks:

```
┌──────────────────────────────────────────────────────────────────────────┐
│                   React 18 + TypeScript + Vite Frontend                   │
│         (Tailwind CSS, Cytoscape.js, Lucide Icons, Canvas Visuals)       │
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │  REST API (JWT Bearer Auth)
┌────────────────────────────────────▼─────────────────────────────────────┐
│                       FastAPI Backend (Python 3.11+)                     │
│  ┌───────────────────────┬──────────────────────┬──────────────────────┐ │
│  │   Auth & RBAC Matrix  │  Ingestion & NLP NER │   Graph Analytics    │ │
│  │  (JWT, bcrypt, Audit) │  (Fuzzy Resolution)  │ (Centrality, Louvain)│ │
│  ├───────────────────────┼──────────────────────┼──────────────────────┤ │
│  │  Graph-RAG Assistant  │  Alerts & Anomaly IF │   Report Generator   │ │
│  │ (Deterministic / LLM) │ (Scikit-Learn/Rules) │  (PDF & JSON Export) │ │
│  └───────────────────────┴──────────────────────┴──────────────────────┘ │
└──────────────────┬──────────────────────────────────────┬────────────────┘
                   │                                      │
   Relational Data & Audit Logs           Property Graph & Traversals
┌──────────────────▼───────────────────┐ ┌────────────────▼────────────────┐
│   PostgreSQL 16 (Production)         │ │   Neo4j 5 Community (Production)  │
│   ─────────── Fallback ───────────   │ │   ─────────── Fallback ────────── │
│   Local SQLite (criminal_network.db) │ │   NetworkX In-Memory Graph Engine │
└──────────────────────────────────────┘ └───────────────────────────────┘
```

- **Relational Fallback:** If PostgreSQL is unreachable, backend automatically falls back to local SQLite (`criminal_network.db`).
- **Graph Fallback:** If Neo4j is unreachable, backend automatically hydrates an in-memory **NetworkX** multi-graph that performs BFS/Dijkstra shortest path, neighbor traversals, and Louvain clustering identically.

---

## ✨ Core Features (Phases 1–14)

1. **Interactive Graph Explorer:** Cytoscape.js graph with force-directed physics, neighborhood expansion (depth 1–3), community color coding, node/edge inspection drawers, and shortest path search.
2. **Dynamic Dashboard:** Real-time metrics counters, entity distributions, alert severity pie charts, importance ranking bars, activity trends, and quick-action navigation.
3. **Deep Entity Investigation:** 360-degree profiles for Persons, Vehicles, Locations, Organizations, Phones, and Bank Accounts with direct connections and metadata.
4. **Interactive Temporal Timeline:** Unified chronological timeline merging CDRs, financial transfers, location visits, and case events with type and date range filters.
5. **Graph Analytics Suite:** Degree centrality, Betweenness centrality, PageRank, Activity scoring, and composite Network Importance Scores (NIS).
6. **Community Detection:** Louvain modularity algorithm detecting operational clusters with automated thematic cluster labeling.
7. **Anomaly Detection & Rule Engine:** Unsupervised Isolation Forest identifying structural and behavioral anomalies merged with deterministic rule checks (structuring, co-location, rapid asset transfer).
8. **Evidence & Chain of Custody:** Provenance modal tracking source documents, timestamps, confidence ratings, and evidentiary records for every graph edge and alert.
9. **Multi-Format Ingestion Pipeline:** Drag-and-drop ingestion of `.txt`, `.csv`, `.json`, and text dossiers with Regex + NLP Named Entity Recognition (NER), fuzzy duplicate resolution, and preview before commit.
10. **Grounded Graph-RAG AI Assistant:** Natural-language interrogation engine grounded strictly in verified DB facts with evidence citations. Deterministic local mode ensures 100% reliability without external API dependencies.
11. **Comprehensive Network Analysis Reports:** 10-section formal dossiers (Target Entity, Case Details, Network Overview, Connections, Centrality, Communities, Anomalies, Timeline, Evidence, and AI Synthesis). Downloadable as professional ReportLab PDF or structured JSON.
12. **Case Management:** Full case docket with CRUD, status updates (`OPEN`, `UNDER INVESTIGATION`, `CLOSED`), and entity association/disassociation.
13. **Security, RBAC & Audit Trail:** 4 distinct user roles enforced on all backend mutating routes (`ADMIN`, `INVESTIGATOR`, `ANALYST`, `VIEWER`), comprehensive 19-event Audit Log with filter pills and role badges.
14. **Fast Demo Navigator:** One-click random exploration bar (`Explore Random Investigation`, `Next Entity`, `Random Case`, `Explore Another Community`) guaranteed to serve non-repeating valid records.

---

## 💻 Technology Stack

| Component | Technologies |
|---|---|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Cytoscape.js, Lucide Icons, Axios |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0 |
| **Graph & Analytics** | NetworkX, Scikit-Learn (Isolation Forest), ReportLab (PDF Generation) |
| **Databases** | PostgreSQL 16, Neo4j 5 Community, Local SQLite (fallback) |
| **Security** | JWT (`python-jose`), Password Hashing (`passlib`, `bcrypt`), CORS Middleware |
| **Deployment** | Docker, Docker Compose, Multi-stage builds |

---

## 📁 Directory & Folder Structure

```
criminal-network-analysis/
├── backend/
│   ├── app/
│   │   ├── ai/                 # Graph-RAG retrieval and deterministic generator
│   │   ├── api/                # FastAPI REST endpoints (auth, network, cases, etc.)
│   │   ├── auth/               # JWT token issuing, bcrypt, RBAC dependency guards
│   │   ├── data/               # Seed generator & synthetic dataset files
│   │   ├── database/           # Connection managers (PostgreSQL/SQLite, Neo4j/NetworkX)
│   │   ├── graph/              # Centrality, Louvain clustering, shortest path algorithms
│   │   ├── models/             # SQLAlchemy ORM schemas (entities, activities, intelligence)
│   │   ├── nlp/                # Ingestion NER, text parsers, entity resolution
│   │   ├── schemas/            # Pydantic request/response models
│   │   └── main.py             # FastAPI entrypoint, router mounts & lifecycle hooks
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable widgets (Navbar, RandomDemoBar, Graph, etc.)
│   │   ├── pages/              # 12 Full Application views (Dashboard, Graph, Cases, etc.)
│   │   ├── services/           # Axios API client modules
│   │   ├── types/              # TypeScript interface definitions
│   │   ├── App.tsx             # Route declarations & AuthProvider
│   │   └── main.tsx            # React DOM mounting
│   ├── Dockerfile
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.ts
├── data/synthetic/             # Seed JSON dossiers
├── docker-compose.yml          # 4-container production deployment
├── .env.example                # Sample environment configurations
└── README.md                   # This documentation
```

---

## ⚙️ Prerequisites & Environment Setup

### Minimum Requirements
- **Node.js**: v18.0+ and `npm` v9.0+
- **Python**: v3.10+ (tested on Python 3.11, 3.12, and 3.14)
- **Docker & Docker Compose**: (Optional, recommended for containerized run)

### 1. Configure Environment Variables
Copy `.env.example` to `.env` in the root directory:
```bash
cp .env.example .env
```

Default contents:
```ini
# Application Secrets
SECRET_KEY=cna_super_secret_jwt_key_investigator_2026_secure
ENVIRONMENT=development

# PostgreSQL Configuration
POSTGRES_USER=analyst
POSTGRES_PASSWORD=analyst_pass
POSTGRES_DB=criminal_network
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# Neo4j Configuration
NEO4J_URI=bolt://neo4j:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=neo4j_pass

# Optional Gemini LLM Key (leave empty for grounded deterministic fallback)
GEMINI_API_KEY=
```

---

## 🐳 Running with Docker Compose

To start all 4 services (**PostgreSQL, Neo4j, FastAPI Backend, and React Frontend**) in containers:

```bash
# 1. Build and start containers in the foreground
docker compose up --build

# Or run in detached background mode:
docker compose up --build -d
```

### Accessing Endpoints
- **React Frontend**: [http://localhost:5173](http://localhost:5173)
- **FastAPI Backend Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Neo4j Browser Console**: [http://localhost:7474](http://localhost:7474) (Login: `neo4j` / `neo4j_pass`)

To stop all containers:
```bash
docker compose down
```

---

## 🛠 Running Manually (Local Development)

If Docker is not running on your host, you can run the system natively. The backend will automatically fall back to **SQLite** (`criminal_network.db`) and **NetworkX** in-memory graph.

### 1. Start the Backend
```bash
cd backend

# Create and activate virtual environment (optional)
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Seed the database (ensures all 60+ entities and 760+ edges exist)
python -m app.data.seeder

# Start FastAPI development server
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Start the Frontend
In a new terminal window:
```bash
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## 🌱 Database Initialization & Seeding

The seed utility populates the database with a high-fidelity, interconnected synthetic dataset meeting all MVP minimum requirements:

```bash
cd backend
python -m app.data.seeder
```

### Verified Seed Minimums:
- **Persons:** 60 entities (P001 – P060)
- **Phones:** 60 devices
- **Vehicles:** 35 registered vehicles
- **Locations:** 30 monitored physical sites
- **Organizations:** 20 registered corporate entities
- **Bank Accounts:** 45 financial accounts
- **Investigative Cases:** 24 active dockets
- **General Case Events:** 115 chronological milestones
- **Call Detail Records:** 195 monitored communications
- **Financial Transactions:** 148 transfers with currency tracking
- **Location Surveillance Events:** 127 recorded sightings
- **Knowledge Graph Edges:** 765 inter-entity relationships
- **Intelligence Alerts:** 36 anomaly and rule detections

---

## 🔐 Demo Credentials & Role-Based Access Control (RBAC)

The system enforces backend-level authorization headers on all mutating routes. Four pre-seeded accounts are provided:

| Username | Password | Role | Permissions |
|---|---|---|---|
| **admin** | `admin2026` | `ADMIN` | Full access. Ingest data, commit dossiers, assign cases, edit alerts, view all logs. |
| **investigator** | `demo123` | `INVESTIGATOR` | Operational access. Upload data, associate cases, edit alert statuses, run AI queries, generate reports. |
| **analyst** | `analyst2026` | `ANALYST` | Analytical access. Run graph analytics, view cases, query AI assistant, export reports. Read-only on cases and alerts. |
| **viewer** | `viewer2026` | `VIEWER` | Audit/Read-Only access. Browse dashboard, view profiles, inspect graph. Cannot mutate cases, commit data, query AI, or generate reports. |

### Backend Enforcement Matrix:
- `POST /api/data/commit` -> **ADMIN ONLY** (403 for others)
- `POST /api/data/upload` -> **ADMIN, INVESTIGATOR** (403 for others)
- `POST /api/cases/{id}/associate` -> **ADMIN, INVESTIGATOR** (403 for others)
- `PUT /api/alerts/{id}/status` -> **ADMIN, INVESTIGATOR** (403 for others)
- `POST /api/reports` -> **ADMIN, INVESTIGATOR, ANALYST** (403 for VIEWER)
- `POST /api/ai/query` -> **ADMIN, INVESTIGATOR, ANALYST** (403 for VIEWER)
- `GET /api/dashboard`, `GET /api/person/{id}`, `GET /api/cases` -> **ALL ROLES** (200)

---

## 🚀 End-to-End Demonstration Walkthrough

Follow this 13-step sequence to demonstrate the entire MVP:

1. **Login**: Navigate to `/login`, click the **"Demo Investigator"** button, and log in.
2. **Dashboard**: Inspect the high-level KPI cards, entity distribution, and severity breakdown.
3. **Fast Search**: In the global search bar, type `P014` (Hassan Qureshi) and press Enter.
4. **Person Investigation**: View Hassan Qureshi's profile, occupation, risk status, and direct linkages.
5. **View Subnetwork**: Click **"Open in Graph"** to explore P014's immediate 1-hop and 2-hop neighborhood.
6. **Graph Navigation**: Click connected node `P001` (Rajesh Sharma) to dynamically transition to Rajesh Sharma's distinct profile.
7. **Vehicle Investigation**: In the connections list, click vehicle `V001` to view make, model, license plate, and registered owner.
8. **Location Investigation**: Click location `L001` (JNPT Container Terminal Port Yard) to inspect coordinates and sightings.
9. **Case Management**: Click **Cases** in the sidebar, open `CASE-2026-001 (Operation Sagar Dhwani)`.
10. **Timeline Analysis**: Filter events by calls, transactions, and surveillance sightings in chronological order.
11. **Alerts & Evidence**: Open `ALT-001` (High Hub Centrality), click **"View Evidence"** to inspect raw provenance records.
12. **AI Graph-RAG Assistant**: In the AI panel, ask:  
   *`"What are the strongest observed connections for Rajesh Sharma?"`*  
   Observe the grounded, hallucination-free answer citing concrete transaction and phone evidence IDs.
13. **Generate Intelligence Report**: Click **"Generate Report"**, view all 10 generated sections, then click **"Export PDF"** and **"Export JSON"**.

---

## 📡 API Reference

All routes are mounted under the `/api` prefix:

### Authentication
- `POST /api/auth/login` — Authenticate and receive JWT bearer token
- `POST /api/auth/logout` — Invalidate session and record audit event
- `GET /api/auth/me` — Return current authenticated user profile and role

### Entities & Investigation
- `GET /api/entities` — List entities with `?entity_type=` filter
- `GET /api/entities/{id}` — Get polymorphic entity details (Vehicle, Location, Org, Account)
- `GET /api/person/{id}` — 360-degree person dossier
- `GET /api/person/{id}/network` — Subgraph neighbors and edges
- `GET /api/person/{id}/timeline` — Chronological event sequence
- `GET /api/person/{id}/evidence` — Evidence records associated with person

### Graph & Analytics
- `GET /api/network/full` — Full property graph up to `limit` nodes
- `GET /api/network/{id}` or `POST /api/network/subgraph` — Entity subnetwork
- `GET /api/network/communities` — Louvain community clusters
- `GET /api/network/centrality` — Degree, betweenness, and PageRank rankings
- `GET /api/network/shortest-path` — Dijkstra shortest path between two nodes

### Ingestion, AI & Reports
- `POST /api/data/upload` — Multipart file upload and NLP entity extraction preview
- `POST /api/data/commit` — Commit extracted entities and edges to knowledge graph
- `POST /api/ai/query` — Grounded Graph-RAG natural language interrogation
- `POST /api/reports` — Generate 10-section intelligence dossier
- `POST /api/reports/export-pdf` — Download styled ReportLab PDF
- `POST /api/reports/export-json` — Download structured JSON dossier

### Demo Navigation & Audit
- `GET /api/random/person` — Non-repeating random Person record
- `GET /api/random/case` — Non-repeating random Case record
- `GET /api/random/community` — Random Community cluster
- `GET /api/audit-logs` — Paginated system audit trail

---

## 🤖 AI & Graph-RAG Configuration

The AI Assistant utilizes a **Graph-RAG** architecture:
1. **Subgraph & Entity Retrieval:** Retrieves target node metrics, 1-hop relations, linked financial transfers, and alerts.
2. **Context Grounding:** Generates an exhaustive factual context prompt containing only verified DB entities.
3. **Execution Modes:**
   - **Deterministic Fallback (Default):** Generates richly formatted, comprehensive intelligence dossiers tailored dynamically to each person's exact graph data without needing any external API keys.
   - **Google Gemini Mode:** If `GEMINI_API_KEY` is provided in `.env`, connects to Google's Gemini models for open-ended natural conversation while enforcing strict factual grounding.

---

## 🧪 Testing & Verification Suites

Automated verification scripts are located in the project:

### 1. Pytest API Regressions
```bash
cd backend
python -m pytest test_phase4_api.py -v --tb=short
```

### 2. Phase 14 Comprehensive Functional & Dynamic Tests
Verifies 85 individual functional checkpoints across all subsystems:
```bash
python verify_phase14_functional.py
# Result: 85/85 passed, 0 failed
```

### 3. Data Minimums Test
Asserts all 13 entity minimum thresholds are satisfied in the live DB:
```bash
python verify_data_minimums.py
# Result: 13/13 passed, 0 failed
```

### 4. End-to-End Demonstration Flow Test
Verifies the complete 13-step sequential user story:
```bash
python verify_phase14_e2e_flow.py
# Result: 13/13 steps passed, 0 failed
```

### 5. Frontend Production Build & TypeScript Verification
```bash
cd frontend
npx tsc --noEmit      # Typecheck: 0 errors
npm run build         # Production bundling: Success
```

---

## ❓ Troubleshooting & FAQ

### 1. PostgreSQL is not running / cannot connect
**Answer:** The application automatically falls back to local SQLite (`criminal_network.db`). No configuration change is required; all features remain fully functional.

### 2. Neo4j connection fails with DNS resolution error
**Answer:** The application seamlessly falls back to the in-memory **NetworkX** graph engine. Graph calculations, subgraphs, and Louvain community detection will continue running locally.

### 3. Missing or empty database records
**Answer:** Re-run the database seeder from the `backend/` directory:
```bash
python -m app.data.seeder
```

### 4. Port 8000 or 5173 is already in use
**Answer:**
- Backend: Change port via `uvicorn app.main:app --port 8001`
- Frontend: Vite will automatically suggest port `5174` or specify via `npm run dev -- --port 5174`

---

## ⚖️ Legal & Ethical Compliance

This software is strictly intended for **demonstration and decision-support purposes**. It uses **100% synthetic, procedurally generated data**. Any resemblance to real persons, living or dead, or real businesses and locations is purely coincidental.
