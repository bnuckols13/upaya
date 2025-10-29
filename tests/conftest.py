"""
Pytest configuration and fixtures for BDAS tests.
"""
import sys
from pathlib import Path
from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database.models import Base, Narrative, Signification


@pytest.fixture(scope="function")
def test_db():
    """Create a temporary in-memory database for testing."""
    # Create in-memory SQLite database
    engine = create_engine("sqlite:///:memory:", echo=False)

    # Create tables
    Base.metadata.create_all(bind=engine)

    # Create session factory
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Provide session
    session = SessionLocal()

    yield session

    # Cleanup
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_narrative_data():
    """Sample narrative data for testing."""
    return {
        "date": date(2025, 10, 15),
        "primary_paramita": "Kshanti",
        "narrative_text": (
            "Today during a therapy session, I practiced patience when "
            "a client arrived late and was defensive. I noticed irritation "
            "rising but chose to stay present and curious rather than reactive. "
            "The session became productive once I let go of my agenda. "
            "This reminded me that patience creates space for genuine connection. "
            "I felt the physical tension in my jaw soften as I made this choice. "
            "Afterwards, the client thanked me for not being judgmental. "
            "This felt like a small but real shift in my practice. "
            "I notice that patience in clinical work is becoming more natural, "
            "though it still requires conscious effort. The key seems to be "
            "noticing the early signs of irritation before they escalate. "
            "I'm learning that patience isn't passive - it's an active choice "
            "to stay present with discomfort. This experience reinforced my "
            "understanding that the Paramitas are interdependent - patience "
            "enabled presence, which enabled wisdom about what was needed. "
            "I'm grateful for these moments of practice in daily life, "
            "where the rubber meets the road and theory becomes embodied reality."
        ),
        "word_count": 197,
    }


@pytest.fixture
def sample_signification_data():
    """Sample signification data for testing."""
    return {
        "authentic": 60.0,
        "performative": 30.0,
        "bypassing": 10.0,
        "transformative": 40.0,
        "neutral": 40.0,
        "reactive": 20.0,
        "context": "Clinical work",
        "secondary_paramitas": "Dana,Prajna",
    }
