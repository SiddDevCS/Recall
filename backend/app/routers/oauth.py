from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user_id
from app.models.entities import OAuthToken
from app.schemas.api import ConnectionStatus
from app.services import google_calendar_service, slack_service
from app.services.auth import create_access_token

router = APIRouter()
settings = get_settings()


@router.get("/status", response_model=ConnectionStatus)
async def connection_status(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(OAuthToken).where(OAuthToken.user_id == user_id))
    tokens = {t.provider: t for t in result.scalars().all()}
    return ConnectionStatus(
        slack_connected="slack" in tokens,
        google_calendar_connected="google" in tokens,
        slack_last_sync=tokens["slack"].updated_at if "slack" in tokens else None,
        google_calendar_last_sync=tokens["google"].updated_at if "google" in tokens else None,
    )


@router.get("/slack/start")
async def slack_oauth_start(user_id: UUID = Depends(get_current_user_id)):
    if not settings.slack_client_id:
        raise HTTPException(status_code=503, detail="Slack OAuth not configured")
    params = {
        "client_id": settings.slack_client_id,
        "scope": settings.slack_scopes,
        "redirect_uri": settings.slack_redirect_uri,
        "state": str(user_id),
    }
    url = f"https://slack.com/oauth/v2/authorize?{urlencode(params)}"
    return {"authorize_url": url}


@router.get("/slack/callback")
async def slack_oauth_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        user_id = UUID(state)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid state") from exc

    from app.services.auth import get_user_by_id

    oauth_data = await slack_service.exchange_slack_code(code)
    await slack_service.upsert_slack_token(db, user_id, oauth_data)

    user = await get_user_by_id(db, user_id)
    email = user.email if user else "user@local"
    token = create_access_token(user_id, email)
    return RedirectResponse(
        f"{settings.frontend_url}/dashboard?slack=connected&token={token}"
    )


@router.get("/google/start")
async def google_oauth_start(user_id: UUID = Depends(get_current_user_id)):
    if not settings.google_client_id:
        raise HTTPException(status_code=503, detail="Google Calendar OAuth not configured")
    url = google_calendar_service.get_google_auth_url(str(user_id))
    return {"authorize_url": url}


@router.get("/google/callback")
async def google_oauth_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        user_id = UUID(state)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid state") from exc

    from app.services.auth import get_user_by_id

    token_response = await google_calendar_service.exchange_google_code(code)
    await google_calendar_service.upsert_google_token(db, user_id, token_response)

    user = await get_user_by_id(db, user_id)
    email = user.email if user else "user@local"
    jwt = create_access_token(user_id, email)
    return RedirectResponse(
        f"{settings.frontend_url}/dashboard?google=connected&token={jwt}"
    )
