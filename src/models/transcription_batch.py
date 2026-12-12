from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


TRANSCRIPTION_BATCH_RETENTION = timedelta(hours=24)


class TranscriptionMediaType(str, Enum):
    VOICE = "voice"
    AUDIO = "audio"
    VIDEO = "video"
    VIDEO_NOTE = "video_note"


class TranscriptionItemStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class TranscriptionBatchStatus(str, Enum):
    COLLECTING = "collecting"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    COMPLETED_WITH_ERRORS = "completed_with_errors"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TranscriptionBatchItem(BaseModel):
    index: int = 0
    message_id: int
    file_id: str
    file_unique_id: str
    media_type: TranscriptionMediaType
    file_format: str
    mime_type: Optional[str] = None
    file_size: int = 0
    duration_seconds: int = 0
    status: TranscriptionItemStatus = TranscriptionItemStatus.PENDING
    transcript: Optional[str] = None
    error_code: Optional[str] = None


class TranscriptionBatch(BaseModel):
    user_id: int
    chat_id: int
    batch_id: str = Field(default_factory=lambda: uuid4().hex)
    status: TranscriptionBatchStatus = TranscriptionBatchStatus.COLLECTING
    items: list[TranscriptionBatchItem] = Field(default_factory=list)
    total_duration_seconds: int = 0
    created_at: Optional[datetime] = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc) + timedelta(minutes=60)
    )
    queued_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    purge_at: Optional[datetime] = None

    @property
    def cleanup_deadline(self) -> datetime | None:
        deadline = self.purge_at
        if (
            deadline is None
            and self.created_at is not None
            and "created_at" in self.model_fields_set
        ):
            deadline = self.created_at + TRANSCRIPTION_BATCH_RETENTION
        if deadline is None:
            return None
        if deadline.tzinfo is None:
            return deadline.replace(tzinfo=timezone.utc)
        return deadline.astimezone(timezone.utc)

    @property
    def is_cleanup_expired(self) -> bool:
        deadline = self.cleanup_deadline
        return deadline is not None and datetime.now(timezone.utc) >= deadline

    @property
    def is_collecting_expired(self) -> bool:
        if self.status != TranscriptionBatchStatus.COLLECTING:
            return False
        now = datetime.now(timezone.utc)
        if self.expires_at.tzinfo is None:
            now = now.replace(tzinfo=None)
        return now > self.expires_at
