# app/websocket/router.py

import json
import uuid

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
)

from sqlalchemy import select

from app.websocket.manager import manager
from app.models.session import StudySession
from app.utils.security import decode_token
from app.database import AsyncSessionLocal
from app.services.cv_service import cv_processor

router = APIRouter()

MAX_FRAME_SIZE = 2_000_000  # 2 MB


def validate_access_token(token: str):
    payload = decode_token(token)

    if payload.get("type") != "access":
        raise Exception("Access token required")

    return payload


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: str,
    token: str,
):
    try:
        payload = validate_access_token(token)

        user_id = uuid.UUID(payload["sub"])
        session_uuid = uuid.UUID(session_id)

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(StudySession).where(
                    StudySession.id == session_uuid,
                    StudySession.user_id == user_id,
                )
            )

            session = result.scalar_one_or_none()

            # Don't reveal whether session exists
            if not session:
                await websocket.close(
                    code=1008,
                    reason="Unauthorized",
                )
                return

            # Only active sessions can connect
            if session.status != "active":
                await websocket.close(
                    code=1008,
                    reason="Unauthorized",
                )
                return

        await manager.connect(
            websocket,
            session_id,
        )

    except Exception:
        await websocket.close(
            code=1008,
            reason="Unauthorized",
        )
        return

    try:
        while True:
            data = await websocket.receive_text()

            if len(data) > MAX_FRAME_SIZE:
                await websocket.send_json(
                    {
                        "error": "payload_too_large"
                    }
                )
                continue

            try:
                payload = json.loads(data)

            except json.JSONDecodeError:
                await websocket.send_json(
                    {
                        "error": "invalid_json"
                    }
                )
                continue

            event_type = payload.get("type")

            if event_type == "session.frame":
                frame_data = payload.get("frame")
                if not frame_data:
                    continue

                # Process frame using GPU-accelerated service
                metrics = cv_processor.process_frame(frame_data)

                if metrics:
                    await manager.send_to_session(
                        session_id,
                        {
                            "type": "focus.update",
                            "focus_score": metrics["focus_score"],
                            "posture_score": metrics["posture_score"],
                            "gaze_on_screen": metrics["gaze_on_screen"],
                            "phone_detected": metrics["phone_detected"],
                            "timestamp": metrics["timestamp"],
                        },
                    )

            elif event_type == "session.ping":

                await websocket.send_json(
                    {
                        "type": "pong"
                    }
                )

            else:

                await websocket.send_json(
                    {
                        "error": "unknown_event"
                    }
                )

    except WebSocketDisconnect:
        manager.disconnect(
            websocket,
            session_id,
        )

    except Exception:
        manager.disconnect(
            websocket,
            session_id,
        )
