import json
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user_id
from app.models.entities import OAuthToken, SlackMessage
from app.services import slack_service
from datetime import UTC, datetime

router = APIRouter()
settings = get_settings()


@router.post("/sync")
async def sync_slack_messages(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Fetch recent messages from authorized Slack channels."""
    count = await slack_service.ingest_recent_messages(db, user_id)
    analyzed = await slack_service.analyze_unprocessed_messages(db, user_id)
    return {"ingested": count, "analyzed": analyzed}


@router.post("/webhook")
async def slack_events_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_slack_signature: str = Header(default="", alias="X-Slack-Signature"),
    x_slack_request_timestamp: str = Header(default="", alias="X-Slack-Request-Timestamp"),
    db: AsyncSession = Depends(get_db),
):
    body = await request.body()
    if settings.slack_signing_secret:
        if not slack_service.verify_slack_signature(
            settings.slack_signing_secret,
            x_slack_request_timestamp,
            body,
            x_slack_signature,
        ):
            raise HTTPException(status_code=401, detail="Invalid Slack signature")

    payload = json.loads(body)
    if payload.get("type") == "url_verification":
        return {"challenge": payload.get("challenge")}

    event = payload.get("event", {})
    if event.get("type") != "message" or event.get("subtype"):
        return {"ok": True}

    team_id = payload.get("team_id")
    # Resolve user via stored token provider metadata (MVP: first slack-connected user)
    result = await db.execute(
        select(OAuthToken).where(OAuthToken.provider == "slack").limit(1)
    )
    token_row = result.scalar_one_or_none()
    if not token_row:
        return {"ok": True}

    user_id = token_row.user_id
    ts = event.get("ts", "")
    existing = await db.execute(
        select(SlackMessage).where(
            SlackMessage.user_id == user_id,
            SlackMessage.slack_message_id == ts,
        )
    )
    if existing.scalar_one_or_none():
        return {"ok": True}

    channel_id = event.get("channel", "unknown")
    text = event.get("text", "")
    ts_float = float(ts) if ts else datetime.now(UTC).timestamp()
    record = SlackMessage(
        user_id=user_id,
        slack_message_id=ts,
        channel_id=channel_id,
        message_text=text,
        sender_id=event.get("user"),
        message_timestamp=datetime.fromtimestamp(ts_float, tz=UTC),
    )
    db.add(record)
    await db.flush()

    background_tasks.add_task(_analyze_user_messages, user_id)
    return {"ok": True}


async def _analyze_user_messages(user_id: UUID):
    from app.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        await slack_service.analyze_unprocessed_messages(db, user_id)
        await db.commit()
