# app/schemas/session.py
from pydantic import BaseModel
import uuid
from datetime import datetime

class SessionStartResponse(BaseModel):
    session_id: uuid.UUID
    started_at: datetime
    status: str

class SessionEndResponse(BaseModel):
    session_id: uuid.UUID
    duration_seconds: int
    avg_focus_score: float | None
    status: str
    report: dict | None = None