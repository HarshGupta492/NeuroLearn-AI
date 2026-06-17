# app/models/session.py

import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Float,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    Enum as SAEnum
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class StudySession(Base):
    __tablename__ = "study_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        index=True
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    duration_seconds: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    avg_focus_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    avg_posture_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    distraction_events: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    status: Mapped[str] = mapped_column(
        SAEnum(
            "active",
            "completed",
            "abandoned",
            name="session_status"
        ),
        default="active",
        nullable=False
    )

    # Relationships

    user = relationship(
        "User",
        back_populates="study_sessions"
    )

    focus_events = relationship(
        "FocusEvent",
        back_populates="session",
        cascade="all, delete-orphan"
    )


class FocusEvent(Base):
    __tablename__ = "focus_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "study_sessions.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        index=True
    )

    focus_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    posture_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    gaze_on_screen: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False
    )

    phone_detected: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    intervention_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    session = relationship(
        "StudySession",
        back_populates="focus_events"
    )