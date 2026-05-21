import hashlib
import hmac
import time
from datetime import UTC, datetime
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.entities import OAuthToken, SlackMessage
from app.services.encryption import decrypt_token, encrypt_token
from app.services.openai_extraction import extract_commitments_from_message
from app.models.entities import ExtractedCommitment

settings = get_settings()
SLACK_API = "https://slack.com/api"


async def exchange_slack_code(code: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{SLACK_API}/oauth.v2.access",
            data={
                "client_id": settings.slack_client_id,
                "client_secret": settings.slack_client_secret,
                "code": code,
                "redirect_uri": settings.slack_redirect_uri,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        if not data.get("ok"):
            raise ValueError(data.get("error", "slack_oauth_failed"))
        return data


async def upsert_slack_token(
    db: AsyncSession,
    user_id: UUID,
    oauth_response: dict,
) -> OAuthToken:
    access = oauth_response["access_token"]
    authed_user = oauth_response.get("authed_user", {})
    team_user = authed_user.get("id") or oauth_response.get("bot_user_id")

    result = await db.execute(
        select(OAuthToken).where(
            OAuthToken.user_id == user_id,
            OAuthToken.provider == "slack",
        )
    )
    token = result.scalar_one_or_none()
    if token:
        token.access_token_encrypted = encrypt_token(access)
        token.provider_user_id = team_user
        token.scopes = settings.slack_scopes
    else:
        token = OAuthToken(
            user_id=user_id,
            provider="slack",
            access_token_encrypted=encrypt_token(access),
            provider_user_id=team_user,
            scopes=settings.slack_scopes,
        )
        db.add(token)
    await db.flush()
    return token


async def get_slack_access_token(db: AsyncSession, user_id: UUID) -> str | None:
    result = await db.execute(
        select(OAuthToken).where(
            OAuthToken.user_id == user_id,
            OAuthToken.provider == "slack",
        )
    )
    token = result.scalar_one_or_none()
    if not token:
        return None
    return decrypt_token(token.access_token_encrypted)


async def slack_api_get(token: str, method: str, **params) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{SLACK_API}/{method}",
            headers={"Authorization": f"Bearer {token}"},
            params=params,
            timeout=30.0,
        )
        resp.raise_for_status()
        data = resp.json()
        if not data.get("ok"):
            raise ValueError(data.get("error", f"slack_{method}_failed"))
        return data


async def ingest_recent_messages(
    db: AsyncSession,
    user_id: UUID,
    *,
    limit_per_channel: int = 20,
) -> int:
    token = await get_slack_access_token(db, user_id)
    if not token:
        return 0

    # groups:read is required to list private channels; fall back to public-only.
    try:
        channels_data = await slack_api_get(
            token,
            "conversations.list",
            types="public_channel,private_channel",
            limit=50,
        )
    except ValueError as exc:
        if str(exc) != "missing_scope":
            raise
        channels_data = await slack_api_get(
            token, "conversations.list", types="public_channel", limit=50
        )
    channels = channels_data.get("channels", [])
    ingested = 0

    for channel in channels:
        if not channel.get("is_member"):
            continue
        channel_id = channel["id"]
        channel_name = channel.get("name", channel_id)
        history = await slack_api_get(
            token,
            "conversations.history",
            channel=channel_id,
            limit=limit_per_channel,
        )
        for msg in history.get("messages", []):
            if msg.get("subtype") or not msg.get("text"):
                continue
            slack_ts = msg["ts"]
            existing = await db.execute(
                select(SlackMessage).where(
                    SlackMessage.user_id == user_id,
                    SlackMessage.slack_message_id == slack_ts,
                )
            )
            if existing.scalar_one_or_none():
                continue

            ts_float = float(slack_ts)
            message_time = datetime.fromtimestamp(ts_float, tz=UTC)
            record = SlackMessage(
                user_id=user_id,
                slack_message_id=slack_ts,
                channel_id=channel_id,
                channel_name=channel_name,
                message_text=msg["text"],
                sender_id=msg.get("user"),
                message_timestamp=message_time,
            )
            db.add(record)
            ingested += 1

    await db.flush()
    return ingested


async def analyze_unprocessed_messages(db: AsyncSession, user_id: UUID) -> int:
    result = await db.execute(
        select(SlackMessage).where(
            SlackMessage.user_id == user_id,
            SlackMessage.analyzed_at.is_(None),
        )
    )
    messages = list(result.scalars().all())
    analyzed = 0

    for msg in messages:
        extraction = await extract_commitments_from_message(
            msg.message_text,
            channel=msg.channel_name or msg.channel_id,
            sender=msg.sender_name or msg.sender_id or "unknown",
        )
        for item in extraction.commitments:
            commitment = ExtractedCommitment(
                user_id=user_id,
                slack_message_id=msg.id,
                task=item.task,
                deadline=item.deadline,
                priority=item.priority,
                raw_extraction=item.model_dump(),
            )
            db.add(commitment)
        msg.analyzed_at = datetime.now(UTC)
        analyzed += 1

    await db.flush()
    return analyzed


def verify_slack_signature(
    signing_secret: str,
    timestamp: str,
    body: bytes,
    signature: str,
) -> bool:
    if abs(time.time() - int(timestamp)) > 60 * 5:
        return False
    basestring = f"v0:{timestamp}:{body.decode()}".encode()
    computed = (
        "v0="
        + hmac.new(signing_secret.encode(), basestring, hashlib.sha256).hexdigest()
    )
    return hmac.compare_digest(computed, signature)
