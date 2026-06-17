# app/models/user.py

import uuid
from datetime import datetime
from sqlalchemy import Boolean

from sqlalchemy import (
    String,
    DateTime,
    Enum as SAEnum
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str | None] = mapped_column(
    String(255),
    nullable=True
    )

    provider: Mapped[str] = mapped_column(
        String(20),
        default="local"
    )

    google_id: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        nullable=True
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        SAEnum(
            "student",
            "teacher",
            "guardian",
            name="user_role"
        ),
        nullable=False,
        default="student"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # Relationships

    study_sessions = relationship(
        "StudySession",
        back_populates="user",
        cascade="all, delete-orphan"
    )