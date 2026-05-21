from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.models.entities import Suggestion, SuggestionStatus
from app.schemas.api import SuggestionOut, SuggestionStatusEnum, SuggestionUpdate
from app.services.suggestion_engine import generate_suggestions_for_user

router = APIRouter()


@router.get("", response_model=list[SuggestionOut])
async def list_suggestions(
    status: str | None = None,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    query = select(Suggestion).where(Suggestion.user_id == user_id)
    if status:
        query = query.where(Suggestion.status == SuggestionStatus(status))
    query = query.order_by(Suggestion.created_at.desc())
    result = await db.execute(query)
    return [SuggestionOut.model_validate(s) for s in result.scalars().all()]


@router.post("/generate", response_model=list[SuggestionOut])
async def generate_suggestions(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    created = await generate_suggestions_for_user(db, user_id)
    return [SuggestionOut.model_validate(s) for s in created]


@router.patch("/{suggestion_id}", response_model=SuggestionOut)
async def update_suggestion(
    suggestion_id: UUID,
    payload: SuggestionUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Suggestion).where(
            Suggestion.id == suggestion_id,
            Suggestion.user_id == user_id,
        )
    )
    suggestion = result.scalar_one_or_none()
    if not suggestion:
        raise HTTPException(status_code=404, detail="Suggestion not found")

    if payload.content is not None:
        suggestion.content = payload.content
    if payload.status is not None:
        suggestion.status = SuggestionStatus(payload.status.value)

    suggestion.updated_at = datetime.now(UTC)
    await db.flush()
    await db.refresh(suggestion)
    return SuggestionOut.model_validate(suggestion)


@router.post("/{suggestion_id}/approve", response_model=SuggestionOut)
async def approve_suggestion(
    suggestion_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await update_suggestion(
        suggestion_id,
        SuggestionUpdate(status=SuggestionStatusEnum.approved),
        user_id,
        db,
    )


@router.post("/{suggestion_id}/dismiss", response_model=SuggestionOut)
async def dismiss_suggestion(
    suggestion_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await update_suggestion(
        suggestion_id,
        SuggestionUpdate(status=SuggestionStatusEnum.dismissed),
        user_id,
        db,
    )
