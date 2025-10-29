"""
BDAS Database Connection Management

Handles database initialization, session management, and connection lifecycle.
"""
import os
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from loguru import logger

from .models import Base

# Database configuration
DB_DIR = Path(__file__).parent.parent.parent / "data"
DB_PATH = DB_DIR / "bdas.db"
DB_URL = f"sqlite:///{DB_PATH}"

# Ensure data directory exists
DB_DIR.mkdir(parents=True, exist_ok=True)


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Enable foreign key constraints for SQLite."""
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# Create engine
engine = create_engine(
    DB_URL,
    echo=False,  # Set to True for SQL query logging
    future=True,
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def init_db() -> None:
    """
    Initialize the database by creating all tables.

    This should be called once when the application starts.
    Safe to call multiple times (won't drop existing tables).
    """
    logger.info(f"Initializing database at {DB_PATH}")
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized successfully")


def get_session() -> Session:
    """
    Get a new database session.

    Returns:
        Session: SQLAlchemy session for database operations.

    Usage:
        session = get_session()
        try:
            # Do database operations
            session.commit()
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
    """
    return SessionLocal()


def get_session_context() -> Generator[Session, None, None]:
    """
    Get a database session as a context manager.

    Yields:
        Session: SQLAlchemy session that auto-closes.

    Usage:
        with get_session_context() as session:
            # Do database operations
            session.commit()
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def reset_db() -> None:
    """
    Drop all tables and recreate them.

    WARNING: This will delete all data! Only use for testing.
    """
    logger.warning("Resetting database - all data will be lost")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    logger.info("Database reset complete")


def backup_db(backup_path: Path = None) -> Path:
    """
    Create a backup copy of the database.

    Args:
        backup_path: Optional path for backup. If None, uses data/backups/
                    with timestamp.

    Returns:
        Path: Location of backup file.
    """
    import shutil
    from datetime import datetime

    if backup_path is None:
        backup_dir = DB_DIR / "backups"
        backup_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = backup_dir / f"bdas_backup_{timestamp}.db"

    if DB_PATH.exists():
        shutil.copy2(DB_PATH, backup_path)
        logger.info(f"Database backed up to {backup_path}")
        return backup_path
    else:
        logger.warning("No database file to backup")
        return None


def get_db_stats() -> dict:
    """
    Get database statistics.

    Returns:
        dict: Database statistics including table counts.
    """
    from .models import Narrative, Signification, WeeklyRating

    session = get_session()
    try:
        stats = {
            "narratives": session.query(Narrative).count(),
            "significations": session.query(Signification).count(),
            "weekly_ratings": session.query(WeeklyRating).count(),
            "db_path": str(DB_PATH),
            "db_size_bytes": DB_PATH.stat().st_size if DB_PATH.exists() else 0,
        }
        return stats
    finally:
        session.close()
