from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.models.entities import CalendarEvent, ExtractedCommitment, Suggestion, SuggestionStatus
from app.schemas.api import BriefingResponse

router = APIRouter()


@router.get("/daily", response_model=BriefingResponse)
async def daily_briefing(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    pending_result = await db.execute(
        select(func.count(Suggestion.id)).where(
            Suggestion.user_id == user_id,
            Suggestion.status == SuggestionStatus.pending,
        )
    )
    pending_count = pending_result.scalar() or 0

    today_start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    approved_result = await db.execute(
        select(func.count(Suggestion.id)).where(
            Suggestion.user_id == user_id,
            Suggestion.status == SuggestionStatus.approved,
            Suggestion.updated_at >= today_start,
        )
    )
    approved_today = approved_result.scalar() or 0

    until = datetime.now(UTC) + timedelta(days=7)
    meetings_result = await db.execute(
        select(func.count(CalendarEvent.id)).where(
            CalendarEvent.user_id == user_id,
            CalendarEvent.start_time >= datetime.now(UTC),
            CalendarEvent.start_time <= until,
        )
    )
    upcoming_meetings = meetings_result.scalar() or 0

    commitments_result = await db.execute(
        select(ExtractedCommitment.task)
        .where(ExtractedCommitment.user_id == user_id)
        .order_by(ExtractedCommitment.created_at.desc())
        .limit(5)
    )
    recent = [row[0] for row in commitments_result.all()]

    if pending_count:
        headline = f"You have {pending_count} suggestion(s) awaiting your review."
    else:
        headline = "You're caught up — no pending AI suggestions."

    return BriefingResponse(
        pending_count=pending_count,
        approved_today=approved_today,
        upcoming_meetings=upcoming_meetings,
        recent_commitments=recent,
        headline=headline,
    )
