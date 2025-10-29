#!/usr/bin/env python3
"""
Initialize the BDAS database.

Creates all tables and sets up the database schema.
Run this once before using the application.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database.db import init_db, get_db_stats, DB_PATH
from loguru import logger


def main():
    """Initialize the database."""
    logger.info("=" * 60)
    logger.info("BDAS Database Initialization")
    logger.info("=" * 60)

    # Initialize database
    init_db()

    # Get stats
    stats = get_db_stats()

    logger.info("\nDatabase initialized successfully!")
    logger.info(f"Location: {DB_PATH}")
    logger.info(f"Tables created: narratives, significations, weekly_ratings")
    logger.info(f"\nCurrent counts:")
    logger.info(f"  - Narratives: {stats['narratives']}")
    logger.info(f"  - Significations: {stats['significations']}")
    logger.info(f"  - Weekly Ratings: {stats['weekly_ratings']}")
    logger.info("\nYou can now run the BDAS app: streamlit run src/data_collection/app.py")


if __name__ == "__main__":
    main()
