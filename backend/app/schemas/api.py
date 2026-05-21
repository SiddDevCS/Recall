from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class SuggestionStatusEnum(str, Enum):
    pending = "pending"
    approved = "approved"
    dismissed = "dismissed"


class SuggestionTypeEnum(str, Enum):
    reminder = "reminder"
    task = "task"
    insight = "insight"
    follow_up = "follow_up"


class UserCreate(BaseModel):
    email: EmailStr
    name: str | None = None


class UserOut(BaseModel):
    id: UUID
    email: str
    name: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConnectionStatus(BaseModel):
    slack_connected: bool
    google_calendar_connected: bool
    slack_last_sync: datetime | None = None
    google_calendar_last_sync: datetime | None = None


class SuggestionOut(BaseModel):
    id: UUID
    type: SuggestionTypeEnum
    content: str
    source_summary: str | None
    status: SuggestionStatusEnum
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SuggestionCreate(BaseModel):
    type: SuggestionTypeEnum = SuggestionTypeEnum.reminder
    content: str
    source_summary: str | None = None


class SuggestionUpdate(BaseModel):
    content: str | None = None
    status: SuggestionStatusEnum | None = None


class ExtractedCommitmentOut(BaseModel):
    task: str
    deadline: str | None = None
    priority: str | None = None
    follow_up: str | None = None


class ExtractionResult(BaseModel):
    commitments: list[ExtractedCommitmentOut] = Field(default_factory=list)
    insights: list[str] = Field(default_factory=list)


class BriefingResponse(BaseModel):
    pending_count: int
    approved_today: int
    upcoming_meetings: int
    recent_commitments: list[str]
    headline: str
