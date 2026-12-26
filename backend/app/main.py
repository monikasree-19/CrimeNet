import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    auth,
    dashboard,
    entities,
    person,
    network,
    cases,
    alerts,
    search,
    analyze,
    ai,
    evidence,
    audit,
    reports,
    ingestion,
    random_investigation,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("cna")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle."""
    # ── Startup ───────────────────────────────────────────────
    logger.info("Starting Criminal Network Analysis System...")

    # 1. PostgreSQL / SQLite — create tables
    try:
        from app.database.connection import init_db, check_postgres_health
        init_db()
        pg_status = check_postgres_health()
        logger.info(f"Database: {pg_status['status']} ({pg_status.get('backend', 'unknown')})")
    except Exception as e:
        logger.error(f"Database init failed: {e}")

    # 2. Neo4j / NetworkX — connect, setup constraints, and hydrate
    try:
        from app.database.neo4j_client import get_graph_client
        graph = get_graph_client()
        graph.setup_constraints()
        graph.hydrate_from_db()
        health = graph.check_health()
        logger.info(f"Graph Engine: {health['status']} ({health.get('engine', 'neo4j')})")
    except Exception as e:
        logger.warning(f"Graph Engine setup: {e}")

    logger.info("System ready.")
    yield

    # ── Shutdown ──────────────────────────────────────────────
    logger.info("Shutting down...")
    try:
        from app.database.neo4j_client import get_graph_client
        get_graph_client().close()
    except Exception:
        pass


app = FastAPI(
    title="AI-Powered Criminal Network Analysis System",
    description="DEMO ENVIRONMENT — SYNTHETIC DATA. Decision-support tool for investigator analysis.",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health & Root ─────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Criminal Network Analysis API",
        "status": "running",
        "demo": True,
    }


@app.get("/health", tags=["Health"])
@app.get("/api/health", tags=["Health"])
def health_check():
    """Combined health check for both databases."""
    from app.database.connection import check_postgres_health
    from app.database.neo4j_client import check_neo4j_health

    pg = check_postgres_health()
    neo = check_neo4j_health()

    overall = "healthy" if pg["status"] == "connected" else "degraded"

    return {
        "status": overall,
        "service": "criminal-network-analysis-api",
        "version": "0.2.0",
        "environment": "DEMO — SYNTHETIC DATA",
        "databases": {
            "postgresql": pg,
            "neo4j": neo,
        },
    }


# ── Mount Routers under /api ──────────────────────────────────
app.include_router(auth.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(entities.router, prefix="/api")
app.include_router(person.router, prefix="/api")
app.include_router(network.router, prefix="/api")
app.include_router(cases.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(analyze.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(evidence.router, prefix="/api")
app.include_router(audit.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(ingestion.router, prefix="/api")
app.include_router(random_investigation.router, prefix="/api")
