from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import (
    CalendarEvent,
    ExtractedCommitment,
    SlackMessage,
    Suggestion,
    SuggestionStatus,
    SuggestionType,
)
from app.schemas.api import ExtractedCommitmentOut


def _normalize_deadline(deadline: str | None) -> str:
    return (deadline or "").strip().lower()


def _event_matches_deadline(event: CalendarEvent, deadline: str | None) -> bool:
    if not deadline:
        return False
    dl = _normalize_deadline(deadline)
    title = event.title.lower()
    weekday_names = [
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday",
    ]
    for day in weekday_names:
        if day in dl and day in title:
            return True
    if dl in title:
        return True
    # Match "Friday" in deadline against events starting that weekday
    event_day = event.start_time.strftime("%A").lower()
    if event_day in dl:
        return True
    return False


def build_suggestion_content(
    commitment: ExtractedCommitmentOut,
    *,
    slack_snippet: str,
    matched_event: CalendarEvent | None,
) -> tuple[str, str]:
    if matched_event:
        content = (
            f"You mentioned \"{commitment.task}\" "
            f"before the \"{matched_event.title}\" "
            f"on {matched_event.start_time.strftime('%A, %b %d')}."
        )
        source = f"Slack: \"{slack_snippet[:120]}...\" · Calendar: {matched_event.title}"
        return content, source

    deadline_part = f" by {commitment.deadline}" if commitment.deadline else ""
    content = f"Reminder: {commitment.task}{deadline_part}."
    source = f"Slack: \"{slack_snippet[:120]}...\""
    return content, source


async def generate_suggestions_for_user(
    db: AsyncSession,
    user_id,
    *,
    lookback_days: int = 14,
    horizon_days: int = 14,
) -> list[Suggestion]:
    since = datetime.now(UTC) - timedelta(days=lookback_days)
    until = datetime.now(UTC) + timedelta(days=horizon_days)

    messages_result = await db.execute(
        select(SlackMessage)
        .where(SlackMessage.user_id == user_id, SlackMessage.message_timestamp >= since)
        .order_by(SlackMessage.message_timestamp.desc())
    )
    messages = list(messages_result.scalars().all())

    events_result = await db.execute(
        select(CalendarEvent).where(
            CalendarEvent.user_id == user_id,
            CalendarEvent.start_time >= datetime.now(UTC),
            CalendarEvent.start_time <= until,
        )
    )
    events = list(events_result.scalars().all())

    commitments_result = await db.execute(
        select(ExtractedCommitment)
        .where(ExtractedCommitment.user_id == user_id)
        .order_by(ExtractedCommitment.created_at.desc())
        .limit(50)
    )
    stored_commitments = {c.id: c for c in commitments_result.scalars().all()}

    created: list[Suggestion] = []
    for commitment in stored_commitments.values():
        existing = await db.execute(
            select(Suggestion).where(
                Suggestion.user_id == user_id,
                Suggestion.related_commitment_id == commitment.id,
                Suggestion.status == SuggestionStatus.pending,
            )
        )
        if existing.scalar_one_or_none():
            continue

        msg = next((m for m in messages if m.id == commitment.slack_message_id), None)
        snippet = msg.message_text if msg else commitment.task

        out = ExtractedCommitmentOut(
            task=commitment.task,
            deadline=commitment.deadline,
            priority=commitment.priority,
        )
        matched = next(
            (e for e in events if _event_matches_deadline(e, commitment.deadline)),
            None,
        )
        content, source = build_suggestion_content(
            out, slack_snippet=snippet, matched_event=matched
        )
        suggestion = Suggestion(
            user_id=user_id,
            type=SuggestionType.reminder,
            content=content,
            source_summary=source,
            status=SuggestionStatus.pending,
            related_commitment_id=commitment.id,
            related_event_id=matched.id if matched else None,
        )
        db.add(suggestion)
        created.append(suggestion)

    await db.flush()
    return created
