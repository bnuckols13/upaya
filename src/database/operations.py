"""
BDAS Database Operations

CRUD operations for narratives and significations.
"""
from datetime import date, datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from loguru import logger

from .models import Narrative, Signification, WeeklyRating
from .db import get_session


def create_narrative_with_signification(
    date: date,
    primary_paramita: str,
    narrative_text: str,
    word_count: int,
    authentic: float,
    performative: float,
    bypassing: float,
    transformative: float,
    neutral: float,
    reactive: float,
    context: str,
    secondary_paramitas: Optional[str] = None,
) -> Tuple[Narrative, Signification]:
    """
    Create a narrative with its signification in a single transaction.

    Args:
        date: Date of the narrative
        primary_paramita: Primary Paramita focus
        narrative_text: The narrative text
        word_count: Word count of narrative
        authentic: Authentic triad value (0-100)
        performative: Performative triad value (0-100)
        bypassing: Bypassing triad value (0-100)
        transformative: Transformative triad value (0-100)
        neutral: Neutral triad value (0-100)
        reactive: Reactive triad value (0-100)
        context: Context category
        secondary_paramitas: Optional comma-separated secondary Paramitas

    Returns:
        Tuple[Narrative, Signification]: Created narrative and signification

    Raises:
        IntegrityError: If date already exists
        ValueError: If validation fails
    """
    session = get_session()
    try:
        # Create narrative
        narrative = Narrative(
            date=date,
            primary_paramita=primary_paramita,
            narrative_text=narrative_text,
            word_count=word_count,
        )
        session.add(narrative)
        session.flush()  # Get narrative.id

        # Create signification
        signification = Signification(
            narrative_id=narrative.id,
            authentic=authentic,
            performative=performative,
            bypassing=bypassing,
            transformative=transformative,
            neutral=neutral,
            reactive=reactive,
            context=context,
            secondary_paramitas=secondary_paramitas,
        )

        # Validate triad sums
        signification.validate_triad_sums()

        session.add(signification)
        session.commit()

        logger.info(f"Created narrative for {date} with signification")
        return narrative, signification

    except IntegrityError as e:
        session.rollback()
        logger.error(f"Failed to create narrative: {e}")
        raise ValueError(f"A narrative already exists for {date}")
    except Exception as e:
        session.rollback()
        logger.error(f"Error creating narrative: {e}")
        raise
    finally:
        session.close()


def get_narrative_by_date(target_date: date) -> Optional[Narrative]:
    """
    Get a narrative by its date.

    Args:
        target_date: The date to search for

    Returns:
        Optional[Narrative]: The narrative if found, None otherwise
    """
    session = get_session()
    try:
        narrative = session.query(Narrative).filter(
            Narrative.date == target_date
        ).first()
        return narrative
    finally:
        session.close()


def get_all_narratives(order_by_date: bool = True) -> List[Narrative]:
    """
    Get all narratives.

    Args:
        order_by_date: If True, order by date descending (newest first)

    Returns:
        List[Narrative]: List of all narratives
    """
    session = get_session()
    try:
        query = session.query(Narrative)
        if order_by_date:
            query = query.order_by(Narrative.date.desc())
        narratives = query.all()
        return narratives
    finally:
        session.close()


def get_narratives_by_paramita(paramita: str) -> List[Narrative]:
    """
    Get all narratives for a specific Paramita.

    Args:
        paramita: The Paramita to filter by

    Returns:
        List[Narrative]: List of narratives with that primary Paramita
    """
    session = get_session()
    try:
        narratives = session.query(Narrative).filter(
            Narrative.primary_paramita == paramita
        ).order_by(Narrative.date.desc()).all()
        return narratives
    finally:
        session.close()


def get_narratives_by_context(context: str) -> List[Narrative]:
    """
    Get all narratives for a specific context.

    Args:
        context: The context to filter by

    Returns:
        List[Narrative]: List of narratives in that context
    """
    session = get_session()
    try:
        narratives = (
            session.query(Narrative)
            .join(Signification)
            .filter(Signification.context == context)
            .order_by(Narrative.date.desc())
            .all()
        )
        return narratives
    finally:
        session.close()


def get_narratives_count() -> int:
    """
    Get total count of narratives.

    Returns:
        int: Number of narratives in database
    """
    session = get_session()
    try:
        count = session.query(Narrative).count()
        return count
    finally:
        session.close()


def get_narratives_this_week() -> int:
    """
    Get count of narratives from the current week.

    Returns:
        int: Number of narratives this week
    """
    from datetime import timedelta

    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())  # Monday

    session = get_session()
    try:
        count = session.query(Narrative).filter(
            Narrative.date >= week_start
        ).count()
        return count
    finally:
        session.close()


def check_date_exists(target_date: date) -> bool:
    """
    Check if a narrative already exists for a given date.

    Args:
        target_date: The date to check

    Returns:
        bool: True if narrative exists, False otherwise
    """
    session = get_session()
    try:
        exists = session.query(Narrative).filter(
            Narrative.date == target_date
        ).first() is not None
        return exists
    finally:
        session.close()


def delete_narrative(narrative_id: int) -> bool:
    """
    Delete a narrative and its signification.

    Args:
        narrative_id: ID of narrative to delete

    Returns:
        bool: True if deleted, False if not found
    """
    session = get_session()
    try:
        narrative = session.query(Narrative).filter(
            Narrative.id == narrative_id
        ).first()

        if narrative:
            session.delete(narrative)  # Cascade will delete signification
            session.commit()
            logger.info(f"Deleted narrative {narrative_id}")
            return True
        else:
            logger.warning(f"Narrative {narrative_id} not found")
            return False
    except Exception as e:
        session.rollback()
        logger.error(f"Error deleting narrative: {e}")
        raise
    finally:
        session.close()


def export_to_dict(narrative: Narrative) -> dict:
    """
    Export a narrative and its signification to a dictionary.

    Args:
        narrative: The narrative to export

    Returns:
        dict: Dictionary representation of narrative and signification
    """
    data = {
        "id": narrative.id,
        "date": narrative.date.isoformat(),
        "primary_paramita": narrative.primary_paramita,
        "narrative_text": narrative.narrative_text,
        "word_count": narrative.word_count,
        "created_at": narrative.created_at.isoformat(),
    }

    if narrative.signification:
        sig = narrative.signification
        data["signification"] = {
            "authentic": sig.authentic,
            "performative": sig.performative,
            "bypassing": sig.bypassing,
            "transformative": sig.transformative,
            "neutral": sig.neutral,
            "reactive": sig.reactive,
            "context": sig.context,
            "secondary_paramitas": sig.secondary_paramitas,
        }

    return data
