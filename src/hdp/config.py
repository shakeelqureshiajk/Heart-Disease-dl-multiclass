"""Configuration management with environment variables and best practices."""

from pathlib import Path
import os
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ====================
# Project Paths
# ====================

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"

# ====================
# Database Configuration (BEST PRACTICES)
# ====================

# Database URL with fallback to SQLite for local testing
# SECURITY: Never hardcode credentials - use .env file instead
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./predictions.db"  # Changed from hardcoded PostgreSQL to SQLite fallback
)

# Validate database URL format
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

logger.info(f"Using database: {DATABASE_URL.split('@')[0]}@***")

# Database connection pool settings
DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "5"))
DATABASE_MAX_OVERFLOW = int(os.getenv("DATABASE_MAX_OVERFLOW", "10"))
DATABASE_POOL_TIMEOUT = int(os.getenv("DATABASE_POOL_TIMEOUT", "30"))
DATABASE_ECHO = os.getenv("DATABASE_ECHO", "false").lower() == "true"

# SQLAlchemy engine options
DATABASE_ENGINE_OPTIONS = {
    "echo": DATABASE_ECHO,
    "pool_size": DATABASE_POOL_SIZE,
    "max_overflow": DATABASE_MAX_OVERFLOW,
    "pool_timeout": DATABASE_POOL_TIMEOUT,
    "pool_pre_ping": True,  # Verify connections before using
    "future": True,  # Use SQLAlchemy 2.0 style
}

# ====================
# Model & ML Configuration
# ====================

RANDOM_STATE = 42
TEST_SIZE = 0.2
VAL_SIZE = 0.1

# Default risk thresholds (probability bands)
RISK_THRESHOLDS = {
    "low": 0.33,
    "medium": 0.66,
}

# ====================
# Environment Detection Functions
# ====================

def is_local_db() -> bool:
    """Check if using local SQLite database."""
    return "sqlite" in DATABASE_URL


def is_postgres_db() -> bool:
    """Check if using PostgreSQL (including Supabase which uses PostgreSQL)."""
    return "postgresql" in DATABASE_URL or "postgres" in DATABASE_URL


def is_supabase_db() -> bool:
    """Check if using Supabase (PostgreSQL-compatible cloud database)."""
    return "supabase" in DATABASE_URL


def get_db_type() -> str:
    """Get human-readable database type for logging and UI."""
    if is_supabase_db():
        return "Supabase (PostgreSQL Cloud)"
    elif is_postgres_db():
        return "PostgreSQL"
    elif is_local_db():
        return "SQLite (Local)"
    else:
        return "Unknown"


def get_db_environment() -> str:
    """Detect if running in local, staging, or production environment."""
    env = os.getenv("ENVIRONMENT", "local").lower()
    return env


# ====================
# Log Configuration Summary
# ====================

logger.info(f"Database Type: {get_db_type()}")
logger.info(f"Environment: {get_db_environment()}")
logger.info(f"Pool Size: {DATABASE_POOL_SIZE}, Max Overflow: {DATABASE_MAX_OVERFLOW}")
logger.info(f"Query Echo: {DATABASE_ECHO}")
