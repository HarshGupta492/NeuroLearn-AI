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
from app.services.rag_service import rag_engine
import time
from typing import Dict, Any

router = APIRouter()

MAX_FRAME_SIZE = 2_000_000  # 2 MB
GAZE_TIMEOUT_SECONDS = 60

# Session state to track gaze away time
# In production, this would be in Redis, but for now we'll use a local dict
session_state: Dict[str, Dict[str, Any]] = {}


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

        # Initialize session state
        session_state[session_id] = {
            "gaze_away_start": None,
            "paused_for_rag": False,
            "current_challenge": None
        }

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

            if event_type == "session.ingest":
                content = payload.get("content")
                if content:
                    await rag_engine.ingest_content(session_id, content)
                    await websocket.send_json({"type": "session.ingested", "status": "success"})

            elif event_type == "session.frame":
                if session_state[session_id]["paused_for_rag"]:
                    continue # Ignore frames while paused

                frame_data = payload.get("frame")
                if not frame_data:
                    continue

                # Process frame using GPU-accelerated service
                metrics = cv_processor.process_frame(frame_data)

                if metrics:
                    gaze_on_screen = metrics.get("gaze_on_screen", True)
                    
                    # Gaze Timeout Logic
                    if not gaze_on_screen:
                        if session_state[session_id]["gaze_away_start"] is None:
                            session_state[session_id]["gaze_away_start"] = time.time()
                        
                        elapsed = time.time() - session_state[session_id]["gaze_away_start"]
                        if elapsed > GAZE_TIMEOUT_SECONDS:
                            # Trigger RAG Challenge
                            challenge = await rag_engine.get_challenge(session_id)
                            if challenge:
                                session_state[session_id]["paused_for_rag"] = True
                                session_state[session_id]["current_challenge"] = challenge
                                await websocket.send_json({
                                    "type": "session.pause",
                                    "reason": "gaze_timeout",
                                    "challenge": challenge["question"]
                                })
                    else:
                        session_state[session_id]["gaze_away_start"] = None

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

            elif event_type == "session.challenge_answer":
                answer = payload.get("answer")
                challenge = session_state[session_id].get("current_challenge")
                
                if challenge and answer:
                    is_correct = await rag_engine.verify_challenge(
                        session_id, 
                        challenge["question"], 
                        answer, 
                        challenge["context_slice"]
                    )
                    
                    if is_correct:
                        session_state[session_id]["paused_for_rag"] = False
                        session_state[session_id]["gaze_away_start"] = None
                        session_state[session_id]["current_challenge"] = None
                        await websocket.send_json({
                            "type": "session.resume",
                            "status": "success"
                        })
                    else:
                        await websocket.send_json({
                            "type": "session.challenge_failed",
                            "message": "Incorrect answer. Please try again."
                        })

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
        rag_engine.wipe_session(session_id)
        if session_id in session_state:
            del session_state[session_id]
        manager.disconnect(
            websocket,
            session_id,
        )

    except Exception:
        rag_engine.wipe_session(session_id)
        if session_id in session_state:
            del session_state[session_id]
        manager.disconnect(
            websocket,
            session_id,
        )
