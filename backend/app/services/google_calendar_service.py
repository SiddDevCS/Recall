"""Google Calendar OAuth and read-only event sync."""

from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.entities import CalendarEvent, OAuthToken
from app.services.encryption import decrypt_token, encrypt_token

settings = get_settings()
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
CALENDAR_API = "https://www.googleapis.com/calendar/v3"
SCOPES = "https://www.googleapis.com/auth/calendar.readonly"


def get_google_auth_url(state: str) -> str:
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": SCOPES,
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


async def exchange_google_code(code: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "code": code,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        resp.raise_for_status()
        return resp.json()


async def _refresh_access_token(refresh_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
        )
        resp.raise_for_status()
        return resp.json()


async def upsert_google_token(
    db: AsyncSession,
    user_id: UUID,
    token_response: dict,
) -> OAuthToken:
    access = token_response["access_token"]
    refresh = token_response.get("refresh_token")
    expires_in = token_response.get("expires_in")
    expires_at = None
    if expires_in:
        expires_at = datetime.now(UTC) + timedelta(seconds=int(expires_in))

    result = await db.execute(
        select(OAuthToken).where(
            OAuthToken.user_id == user_id,
            OAuthToken.provider == "google",
        )
    )
    token = result.scalar_one_or_none()
    if token:
        token.access_token_encrypted = encrypt_token(access)
        if refresh:
            token.refresh_token_encrypted = encrypt_token(refresh)
        token.token_expires_at = expires_at
    else:
        token = OAuthToken(
            user_id=user_id,
            provider="google",
            access_token_encrypted=encrypt_token(access),
            refresh_token_encrypted=encrypt_token(refresh) if refresh else None,
            token_expires_at=expires_at,
        )
        db.add(token)
    await db.flush()
    return token


async def _get_valid_access_token(db: AsyncSession, token_row: OAuthToken) -> str | None:
    if (
        token_row.token_expires_at
        and token_row.token_expires_at > datetime.now(UTC) + timedelta(minutes=2)
    ):
        return decrypt_token(token_row.access_token_encrypted)

    if not token_row.refresh_token_encrypted:
        return decrypt_token(token_row.access_token_encrypted)

    refresh = decrypt_token(token_row.refresh_token_encrypted)
    refreshed = await _refresh_access_token(refresh)
    token_row.access_token_encrypted = encrypt_token(refreshed["access_token"])
    if refreshed.get("expires_in"):
        token_row.token_expires_at = datetime.now(UTC) + timedelta(
            seconds=int(refreshed["expires_in"])
        )
    await db.flush()
    return decrypt_token(token_row.access_token_encrypted)


def _parse_event_time(value: dict) -> datetime:
    if "dateTime" in value:
        raw = value["dateTime"].replace("Z", "+00:00")
        return datetime.fromisoformat(raw)
    # All-day events use date only
    return datetime.fromisoformat(value["date"] + "T00:00:00+00:00")


async def sync_calendar_events(db: AsyncSession, user_id: UUID) -> int:
    result = await db.execute(
        select(OAuthToken).where(
            OAuthToken.user_id == user_id,
            OAuthToken.provider == "google",
        )
    )
    token_row = result.scalar_one_or_none()
    if not token_row:
        return 0

    access = await _get_valid_access_token(db, token_row)
    if not access:
        return 0

    time_min = datetime.now(UTC).isoformat()
    time_max = (datetime.now(UTC) + timedelta(days=14)).isoformat()

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{CALENDAR_API}/calendars/primary/events",
            headers={"Authorization": f"Bearer {access}"},
            params={
                "timeMin": time_min,
                "timeMax": time_max,
                "singleEvents": "true",
                "orderBy": "startTime",
                "maxResults": 50,
            },
            timeout=30.0,
        )
        resp.raise_for_status()
        events = resp.json().get("items", [])

    synced = 0
    for ev in events:
        external_id = ev["id"]
        existing = await db.execute(
            select(CalendarEvent).where(
                CalendarEvent.user_id == user_id,
                CalendarEvent.external_event_id == external_id,
            )
        )
        if existing.scalar_one_or_none():
            continue
        start_raw = ev.get("start", {})
        end_raw = ev.get("end", {})
        if "dateTime" not in start_raw and "date" not in start_raw:
            continue
        start_time = _parse_event_time(start_raw)
        end_time = _parse_event_time(end_raw) if end_raw else start_time + timedelta(hours=1)
        db.add(
            CalendarEvent(
                user_id=user_id,
                external_event_id=external_id,
                title=ev.get("summary", "Untitled"),
                start_time=start_time,
                end_time=end_time,
                location=ev.get("location"),
            )
        )
        synced += 1
    await db.flush()
    return synced
