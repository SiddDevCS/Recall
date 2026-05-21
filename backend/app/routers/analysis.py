from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.api import ExtractionResult
from app.services.openai_extraction import extract_commitments_from_message
from app.services import slack_service
from app.services.suggestion_engine import generate_suggestions_for_user
from app.services import google_calendar_service

router = APIRouter()


class AnalyzeTextRequest(BaseModel):
    text: str
    channel: str = "demo"
    sender: str = "you"


@router.post("/extract", response_model=ExtractionResult)
async def extract_from_text(payload: AnalyzeTextRequest):
    return await extract_commitments_from_message(
        payload.text, channel=payload.channel, sender=payload.sender
    )


@router.post("/pipeline")
async def run_full_pipeline(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Sync Slack → analyze → sync calendar → generate suggestions. No autonomous actions."""
    try:
        ingested = await slack_service.ingest_recent_messages(db, user_id)
    except ValueError as exc:
        if str(exc) == "missing_scope":
            raise HTTPException(
                status_code=400,
                detail=(
                    "Slack token is missing required scopes. In your Slack app add Bot scopes "
                    "channels:read and groups:read, reinstall the app, then Connect Slack again."
                ),
            ) from exc
        raise
    analyzed = await slack_service.analyze_unprocessed_messages(db, user_id)
    calendar_synced = await google_calendar_service.sync_calendar_events(db, user_id)
    suggestions = await generate_suggestions_for_user(db, user_id)
    return {
        "ingested_messages": ingested,
        "analyzed_messages": analyzed,
        "calendar_events_synced": calendar_synced,
        "suggestions_created": len(suggestions),
    }
