import os
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

from pathlib import Path

# Read DATABASE_URL; default to PostgreSQL in Docker
_raw_url = os.getenv(
    "DATABASE_URL",
    "postgresql://analyst:analyst_pass@postgres:5432/criminal_network",
)

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
CANONICAL_DB_FILE = (BACKEND_DIR / "criminal_network.db").resolve()

# Handle different DB backends with auto-fallback for local testing
if _raw_url.startswith("sqlite"):
    DATABASE_URL = _raw_url
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        connect_args={"check_same_thread": False},
        echo=False,
    )
else:
    # Attempt PostgreSQL connection
    candidate_url = _raw_url.replace("postgresql+asyncpg://", "postgresql://")
    try:
        candidate_engine = create_engine(
            candidate_url,
            pool_pre_ping=True,
            connect_args={},
            pool_size=10,
            max_overflow=20,
            echo=False,
        )
        with candidate_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        DATABASE_URL = candidate_url
        engine = candidate_engine
        logger.info(f"Connected to PostgreSQL database at {candidate_url.split('@')[-1]}")
    except Exception as ex:
        logger.warning(
            f"PostgreSQL unreachable at {candidate_url.split('@')[-1] if '@' in candidate_url else candidate_url} ({ex}). "
            f"Falling back to local SQLite database for local development: {CANONICAL_DB_FILE.name}"
        )
        DATABASE_URL = f"sqlite:///{str(CANONICAL_DB_FILE).replace(os.sep, '/')}"
        engine = create_engine(
            DATABASE_URL,
            pool_pre_ping=True,
            connect_args={"check_same_thread": False},
            echo=False,
        )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency: yields a sync SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables defined by SQLAlchemy models."""
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created / verified.")


def check_postgres_health() -> dict:
    """Test database connectivity. Returns status dict."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        backend_type = "sqlite" if DATABASE_URL.startswith("sqlite") else "postgresql"
        return {
            "status": "connected",
            "backend": backend_type,
            "target": DATABASE_URL.split("@")[-1] if "@" in DATABASE_URL else DATABASE_URL
        }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return {"status": "error", "detail": str(e)}

