import uuid
from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.session import StudySession, FocusEvent
from app.services.rag_service import rag_engine

class ReportGenerator:
    """
    Generates detailed study reports for sessions.
    Aggregates CV metrics and incorporates RAG-based AI insights.
    """
    
    REPORT_THRESHOLD_SECONDS = 1.5 * 3600  # 1.5 hours

    @staticmethod
    async def generate_session_report(session_id: uuid.UUID, db: AsyncSession):
        # 1. Fetch Session Data
        result = await db.execute(
            select(StudySession).where(StudySession.id == session_id)
        )
        session = result.scalar_one_or_none()
        
        if not session:
            return None

        # 2. Check duration
        duration = session.duration_seconds or 0
        if duration < ReportGenerator.REPORT_THRESHOLD_SECONDS:
            return {"status": "skipped", "reason": "Duration less than 1.5 hours"}

        # 3. Aggregate Focus Events
        event_result = await db.execute(
            select(FocusEvent).where(FocusEvent.session_id == session_id)
        )
        events = event_result.scalars().all()
        
        if not events:
            return {"status": "error", "reason": "No focus events found"}

        # 4. Calculate Detailed Metrics
        total_events = len(events)
        slouch_count = sum(1 for e in events if e.posture_score < 70)
        off_screen_count = sum(1 for e in events if not e.gaze_on_screen)
        phone_count = sum(1 for e in events if e.phone_detected)
        
        avg_focus = sum(e.focus_score for e in events) / total_events
        avg_posture = sum(e.posture_score for e in events) / total_events

        # 5. Build Comprehensive Report
        report = {
            "session_id": str(session_id),
            "summary": {
                "duration_formatted": str(timedelta(seconds=duration)),
                "overall_focus_score": round(avg_focus, 2),
                "overall_posture_score": round(avg_posture, 2),
            },
            "behavioral_analysis": {
                "slouching_frequency": f"{round((slouch_count/total_events)*100, 1)}%",
                "distraction_level": "High" if phone_count > 5 else "Low",
                "screen_retention": f"{round((1 - off_screen_count/total_events)*100, 1)}%"
            },
            "categories": {
                "iris_tracking": "High Fidelity (Full Resolution)",
                "slouching_detection": "Active (Eye-Level Threshold)",
                "phone_surveillance": "Active (YOLOv8)"
            },
            "ai_insights": None,
            "recommendation": "Maintain eye level above screen center to reduce fatigue." if slouch_count > 10 else "Great posture maintained."
        }
        
        # 6. Optional: Add AI Insights if RAG context exists
        session_id_str = str(session_id)
        if session_id_str in rag_engine.sessions:
            metrics = {
                "avg_focus": avg_focus,
                "avg_posture": avg_posture,
                "off_screen_ratio": off_screen_count / total_events,
                "phone_detected": phone_count > 0
            }
            content_summary = rag_engine.sessions[session_id_str].get("raw_content", "")[:1000]
            report["ai_insights"] = rag_engine.provider.generate_summary(metrics, content_summary)

        return report

# Global instance
report_generator = ReportGenerator()
