import json
from typing import Any

from openai import AsyncOpenAI

from app.config import get_settings
from app.schemas.api import ExtractedCommitmentOut, ExtractionResult

EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "commitments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "task": {"type": "string"},
                    "deadline": {"type": ["string", "null"]},
                    "priority": {"type": ["string", "null"]},
                    "follow_up": {"type": ["string", "null"]},
                },
                "required": ["task", "deadline", "priority", "follow_up"],
                "additionalProperties": False,
            },
        },
        "insights": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": ["commitments"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """You are an assistant that extracts work commitments, deadlines, follow-ups, and priorities from workplace Slack messages.

Rules:
- Only extract explicit or strongly implied commitments (things the speaker said they will do).
- Never invent tasks that are not supported by the message.
- Return structured JSON only.
- If nothing actionable exists, return an empty commitments array.
- Priority must be one of: low, medium, high, or null."""

USER_PROMPT_TEMPLATE = """Analyze this Slack message and extract commitments:

Channel: {channel}
Sender: {sender}
Message:
\"\"\"
{text}
\"\"\"
"""


async def extract_commitments_from_message(
    message_text: str,
    *,
    channel: str = "unknown",
    sender: str = "unknown",
) -> ExtractionResult:
    settings = get_settings()
    if not settings.openai_api_key:
        return _mock_extraction(message_text)

    try:
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": USER_PROMPT_TEMPLATE.format(
                        channel=channel, sender=sender, text=message_text
                    ),
                },
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "commitment_extraction",
                    "strict": True,
                    "schema": EXTRACTION_SCHEMA,
                },
            },
        )
        raw = response.choices[0].message.content or "{}"
        data: dict[str, Any] = json.loads(raw)
        commitments = [
            ExtractedCommitmentOut(**item) for item in data.get("commitments", [])
        ]
        return ExtractionResult(
            commitments=commitments,
            insights=data.get("insights", []),
        )
    except Exception:
        return _mock_extraction(message_text)


def _mock_extraction(message_text: str) -> ExtractionResult:
    """Fallback when OPENAI_API_KEY is unset — useful for local dev."""
    lower = message_text.lower()
    commitments: list[ExtractedCommitmentOut] = []
    commitment_phrases = (
        "i'll",
        "i will",
        "i'll send",
        "before friday",
        "by friday",
        "don't forget",
        "dont forget",
        "schedule a meeting",
        "send the",
    )
    if any(p in lower for p in commitment_phrases):
        task = message_text.strip()[:200]
        if len(message_text) > 200:
            task = task + "..."
        commitments.append(
            ExtractedCommitmentOut(
                task=task,
                deadline="Friday" if "friday" in lower else None,
                priority="high" if "urgent" in lower or "asap" in lower else "medium",
                follow_up="Review in Recall and approve or edit the suggestion",
            )
        )
    return ExtractionResult(commitments=commitments, insights=[])
