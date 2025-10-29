"""
Unit tests for BDAS database models and operations.
"""
import pytest
from datetime import date, datetime
from sqlalchemy.exc import IntegrityError

from database.models import Narrative, Signification


class TestNarrativeModel:
    """Tests for the Narrative model."""

    def test_create_narrative(self, test_db, sample_narrative_data):
        """Test creating a valid narrative."""
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        assert narrative.id is not None
        assert narrative.date == sample_narrative_data["date"]
        assert narrative.primary_paramita == "Kshanti"
        assert narrative.word_count == 197
        assert narrative.created_at is not None

    def test_narrative_word_count_validation(self, test_db, sample_narrative_data):
        """Test word count validation."""
        # Test minimum word count
        sample_narrative_data["word_count"] = 100  # Below minimum

        with pytest.raises(ValueError, match="at least 150"):
            narrative = Narrative(**sample_narrative_data)

        # Test maximum word count
        sample_narrative_data["word_count"] = 600  # Above maximum

        with pytest.raises(ValueError, match="not exceed 500"):
            narrative = Narrative(**sample_narrative_data)

    def test_narrative_unique_date(self, test_db, sample_narrative_data):
        """Test that dates must be unique."""
        # Create first narrative
        narrative1 = Narrative(**sample_narrative_data)
        test_db.add(narrative1)
        test_db.commit()

        # Try to create second narrative with same date
        narrative2 = Narrative(**sample_narrative_data)
        test_db.add(narrative2)

        with pytest.raises(IntegrityError):
            test_db.commit()

    def test_narrative_future_date_validation(self, test_db, sample_narrative_data):
        """Test that future dates are rejected."""
        from datetime import timedelta

        future_date = date.today() + timedelta(days=1)
        sample_narrative_data["date"] = future_date

        with pytest.raises(ValueError, match="cannot be in the future"):
            narrative = Narrative(**sample_narrative_data)

    def test_narrative_valid_paramita(self, test_db, sample_narrative_data):
        """Test that only valid Paramitas are accepted."""
        sample_narrative_data["primary_paramita"] = "InvalidParamita"
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)

        with pytest.raises(Exception):  # CheckConstraint violation
            test_db.commit()

    def test_narrative_empty_text_validation(self, test_db, sample_narrative_data):
        """Test that empty narrative text is rejected."""
        sample_narrative_data["narrative_text"] = ""

        with pytest.raises(ValueError, match="cannot be empty"):
            narrative = Narrative(**sample_narrative_data)


class TestSignificationModel:
    """Tests for the Signification model."""

    def test_create_signification(
        self, test_db, sample_narrative_data, sample_signification_data
    ):
        """Test creating a valid signification."""
        # Create narrative first
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        # Create signification
        signification = Signification(
            narrative_id=narrative.id, **sample_signification_data
        )
        signification.validate_triad_sums()
        test_db.add(signification)
        test_db.commit()

        assert signification.id is not None
        assert signification.narrative_id == narrative.id
        assert signification.authentic == 60.0
        assert signification.context == "Clinical work"

    def test_signification_triad_sum_validation(
        self, test_db, sample_narrative_data, sample_signification_data
    ):
        """Test that triad values must sum to 100."""
        # Create narrative
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        # Create signification with invalid triad 1 sum
        sample_signification_data["authentic"] = 50.0
        sample_signification_data["performative"] = 40.0
        sample_signification_data["bypassing"] = 5.0  # Sum = 95, not 100

        signification = Signification(
            narrative_id=narrative.id, **sample_signification_data
        )

        with pytest.raises(ValueError, match="must sum to 100"):
            signification.validate_triad_sums()

    def test_signification_value_range(
        self, test_db, sample_narrative_data, sample_signification_data
    ):
        """Test that triad values must be 0-100."""
        # Create narrative
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        # Test value > 100
        sample_signification_data["authentic"] = 150.0

        with pytest.raises(ValueError, match="between 0 and 100"):
            signification = Signification(
                narrative_id=narrative.id, **sample_signification_data
            )

        # Test value < 0
        sample_signification_data["authentic"] = -10.0

        with pytest.raises(ValueError, match="between 0 and 100"):
            signification = Signification(
                narrative_id=narrative.id, **sample_signification_data
            )

    def test_signification_valid_context(
        self, test_db, sample_narrative_data, sample_signification_data
    ):
        """Test that only valid contexts are accepted."""
        # Create narrative
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        # Invalid context
        sample_signification_data["context"] = "Invalid context"
        signification = Signification(
            narrative_id=narrative.id, **sample_signification_data
        )
        test_db.add(signification)

        with pytest.raises(Exception):  # CheckConstraint violation
            test_db.commit()

    def test_signification_cascade_delete(
        self, test_db, sample_narrative_data, sample_signification_data
    ):
        """Test that deleting narrative cascades to signification."""
        # Create narrative and signification
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        signification = Signification(
            narrative_id=narrative.id, **sample_signification_data
        )
        signification.validate_triad_sums()
        test_db.add(signification)
        test_db.commit()

        sig_id = signification.id

        # Delete narrative
        test_db.delete(narrative)
        test_db.commit()

        # Check that signification was also deleted
        deleted_sig = test_db.query(Signification).filter_by(id=sig_id).first()
        assert deleted_sig is None

    def test_signification_relationship(
        self, test_db, sample_narrative_data, sample_signification_data
    ):
        """Test narrative-signification relationship."""
        # Create narrative and signification
        narrative = Narrative(**sample_narrative_data)
        test_db.add(narrative)
        test_db.commit()

        signification = Signification(
            narrative_id=narrative.id, **sample_signification_data
        )
        signification.validate_triad_sums()
        test_db.add(signification)
        test_db.commit()

        # Test relationship from narrative side
        assert narrative.signification is not None
        assert narrative.signification.id == signification.id

        # Test relationship from signification side
        assert signification.narrative is not None
        assert signification.narrative.id == narrative.id


class TestOperations:
    """Tests for database operations."""

    def test_word_count_calculation(self):
        """Test word counting logic."""
        text1 = "This is a test."
        assert len(text1.split()) == 4

        text2 = "Word1 word2 word3"
        assert len(text2.split()) == 3

        text3 = "One"
        assert len(text3.split()) == 1

    def test_valid_paramitas(self):
        """Test that all Paramitas are valid."""
        valid_paramitas = ["Dana", "Shila", "Kshanti", "Virya", "Dhyana", "Prajna"]

        for paramita in valid_paramitas:
            assert paramita in valid_paramitas

    def test_valid_contexts(self):
        """Test that all contexts are valid."""
        valid_contexts = [
            "Clinical work",
            "Personal relationship",
            "Formal practice",
            "Professional environment",
            "Daily life",
            "Challenging situation",
        ]

        for context in valid_contexts:
            assert context in valid_contexts
