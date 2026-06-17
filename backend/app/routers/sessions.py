# app/routers/sessions.py

import uuid
from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.session import (
    StudySession,
    FocusEvent,
)
from app.schemas.session import (
    SessionStartResponse,
    SessionEndResponse,
)
from app.utils.security import (
    validate_access_token,
)
from app.services.report_service import report_generator

router = APIRouter(tags=["sessions"])

security = HTTPBearer()


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    ),
):
    try:
        payload = validate_access_token(
            credentials.credentials
        )

        return uuid.UUID(
            payload.get("sub")
        )

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


@router.post(
    "/start",
    response_model=SessionStartResponse,
)
async def start_session(
    user_id: uuid.UUID = Depends(
        get_current_user_id
    ),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(
        select(StudySession).where(
            StudySession.user_id == user_id,
            StudySession.status == "active",
        )
    )

    active_session = (
        existing.scalar_one_or_none()
    )

    if active_session:
        raise HTTPException(
            status_code=400,
            detail="An active session already exists",
        )

    session = StudySession(
        user_id=user_id
    )

    db.add(session)

    await db.flush()
    await db.commit()
    await db.refresh(session)

    return SessionStartResponse(
        session_id=session.id,
        started_at=session.started_at,
        status=session.status,
    )


@router.post(
    "/{session_id}/end",
    response_model=SessionEndResponse,
)
async def end_session(
    session_id: str,
    user_id: uuid.UUID = Depends(
        get_current_user_id
    ),
    db: AsyncSession = Depends(get_db),
):
    try:
        session_uuid = uuid.UUID(
            session_id
        )

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid session ID",
        )

    result = await db.execute(
        select(StudySession).where(
            StudySession.id == session_uuid,
            StudySession.user_id == user_id,
        )
    )

    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    if session.status == "completed":
        raise HTTPException(
            status_code=400,
            detail="Session already completed",
        )

    if session.ended_at:
        raise HTTPException(
            status_code=400,
            detail="Session already ended",
        )

    now = datetime.utcnow()

    duration = int(
        (
            now - session.started_at
        ).total_seconds()
    )

    avg_result = await db.execute(
        select(
            func.avg(
                FocusEvent.focus_score
            )
        ).where(
            FocusEvent.session_id
            == session.id
        )
    )

    avg_focus = avg_result.scalar()

    session.ended_at = now
    session.duration_seconds = duration
    session.avg_focus_score = avg_focus
    session.status = "completed"

    await db.flush()
    await db.commit()
    await db.refresh(session)

    # Generate detailed report for sessions > 1.5 hours
    report = await report_generator.generate_session_report(session.id, db)

    return SessionEndResponse(
        session_id=session.id,
        duration_seconds=duration,
        avg_focus_score=avg_focus,
        status=session.status,
        report=report if report and report.get("status") != "skipped" else None
    )
