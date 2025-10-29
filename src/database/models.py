"""
BDAS Database Models

SQLAlchemy ORM models for narratives and significations.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Date,
    DateTime,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import declarative_base, relationship, validates

Base = declarative_base()


class Narrative(Base):
    """
    Narrative model for daily contemplative practice stories.

    Stores the core narrative text with metadata about date, primary Paramita,
    and word count.
    """
    __tablename__ = "narratives"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, unique=True, index=True)
    primary_paramita = Column(String(20), nullable=False)
    narrative_text = Column(Text, nullable=False)
    word_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    # Relationship
    signification = relationship(
        "Signification",
        back_populates="narrative",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint('word_count >= 150 AND word_count <= 500',
                       name='word_count_range'),
        CheckConstraint(
            "primary_paramita IN ('Dana', 'Shila', 'Kshanti', 'Virya', 'Dhyana', 'Prajna')",
            name='valid_paramita'
        ),
    )

    @validates('narrative_text')
    def validate_narrative_text(self, key: str, value: str) -> str:
        """Validate that narrative text is not empty."""
        if not value or not value.strip():
            raise ValueError("Narrative text cannot be empty")
        return value.strip()

    @validates('word_count')
    def validate_word_count(self, key: str, value: int) -> int:
        """Validate word count is within acceptable range."""
        if value < 150:
            raise ValueError("Word count must be at least 150 words")
        if value > 500:
            raise ValueError("Word count must not exceed 500 words")
        return value

    @validates('date')
    def validate_date(self, key: str, value: datetime) -> datetime:
        """Validate that date is not in the future."""
        if value > datetime.now().date():
            raise ValueError("Date cannot be in the future")
        return value

    def __repr__(self) -> str:
        return f"<Narrative(id={self.id}, date={self.date}, paramita={self.primary_paramita})>"


class Signification(Base):
    """
    Signification model for SenseMaker self-interpretation.

    Stores triad placements (Practice Authenticity and Impact Quality)
    and context metadata for each narrative.
    """
    __tablename__ = "significations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    narrative_id = Column(
        Integer,
        ForeignKey("narratives.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    # Triad 1: Practice Authenticity
    authentic = Column(Float, nullable=False)
    performative = Column(Float, nullable=False)
    bypassing = Column(Float, nullable=False)

    # Triad 2: Impact Quality
    transformative = Column(Float, nullable=False)
    neutral = Column(Float, nullable=False)
    reactive = Column(Float, nullable=False)

    # Context metadata
    context = Column(String(100), nullable=False)
    secondary_paramitas = Column(Text, nullable=True)  # Comma-separated

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    narrative = relationship("Narrative", back_populates="signification")

    # Constraints
    __table_args__ = (
        CheckConstraint('authentic >= 0 AND authentic <= 100',
                       name='authentic_range'),
        CheckConstraint('performative >= 0 AND performative <= 100',
                       name='performative_range'),
        CheckConstraint('bypassing >= 0 AND bypassing <= 100',
                       name='bypassing_range'),
        CheckConstraint('transformative >= 0 AND transformative <= 100',
                       name='transformative_range'),
        CheckConstraint('neutral >= 0 AND neutral <= 100',
                       name='neutral_range'),
        CheckConstraint('reactive >= 0 AND reactive <= 100',
                       name='reactive_range'),
        CheckConstraint(
            "context IN ('Clinical work', 'Personal relationship', 'Formal practice', "
            "'Professional environment', 'Daily life', 'Challenging situation')",
            name='valid_context'
        ),
    )

    @validates('authentic', 'performative', 'bypassing')
    def validate_triad_1(self, key: str, value: float) -> float:
        """Validate triad 1 values are within range."""
        if value < 0 or value > 100:
            raise ValueError(f"{key} must be between 0 and 100")
        return value

    @validates('transformative', 'neutral', 'reactive')
    def validate_triad_2(self, key: str, value: float) -> float:
        """Validate triad 2 values are within range."""
        if value < 0 or value > 100:
            raise ValueError(f"{key} must be between 0 and 100")
        return value

    def validate_triad_sums(self) -> None:
        """
        Validate that both triads sum to 100.

        This should be called after all values are set.

        Raises:
            ValueError: If triads don't sum to 100 (within tolerance).
        """
        triad_1_sum = self.authentic + self.performative + self.bypassing
        triad_2_sum = self.transformative + self.neutral + self.reactive

        tolerance = 0.01  # Allow small floating point errors

        if abs(triad_1_sum - 100) > tolerance:
            raise ValueError(
                f"Practice Authenticity triad must sum to 100, got {triad_1_sum}"
            )

        if abs(triad_2_sum - 100) > tolerance:
            raise ValueError(
                f"Impact Quality triad must sum to 100, got {triad_2_sum}"
            )

    def __repr__(self) -> str:
        return (
            f"<Signification(id={self.id}, narrative_id={self.narrative_id}, "
            f"context={self.context})>"
        )


class WeeklyRating(Base):
    """
    Weekly Paramita ratings (0-10 scale).

    To be added in future iteration. Placeholder for now.
    """
    __tablename__ = "weekly_ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    week_number = Column(Integer, nullable=False)
    week_start_date = Column(Date, nullable=False, unique=True, index=True)

    # Six Paramitas (0-10 scale)
    dana = Column(Float, nullable=False)
    shila = Column(Float, nullable=False)
    kshanti = Column(Float, nullable=False)
    virya = Column(Float, nullable=False)
    dhyana = Column(Float, nullable=False)
    prajna = Column(Float, nullable=False)

    # Optional reflection
    reflection = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        CheckConstraint('dana >= 0 AND dana <= 10', name='dana_range'),
        CheckConstraint('shila >= 0 AND shila <= 10', name='shila_range'),
        CheckConstraint('kshanti >= 0 AND kshanti <= 10', name='kshanti_range'),
        CheckConstraint('virya >= 0 AND virya <= 10', name='virya_range'),
        CheckConstraint('dhyana >= 0 AND dhyana <= 10', name='dhyana_range'),
        CheckConstraint('prajna >= 0 AND prajna <= 10', name='prajna_range'),
    )

    def __repr__(self) -> str:
        return f"<WeeklyRating(week={self.week_number}, date={self.week_start_date})>"
