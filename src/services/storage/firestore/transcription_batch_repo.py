from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from pydantic import TypeAdapter, ValidationError

try:
    from google.cloud import firestore as firestore_module
except Exception:  # pragma: no cover - optional dependency
    firestore_module: Any = None  # type: ignore[no-redef]

from src.config.settings import get_settings
from src.models.transcription_batch import (
    TRANSCRIPTION_BATCH_RETENTION,
    TranscriptionBatch,
    TranscriptionBatchItem,
    TranscriptionBatchStatus,
    TranscriptionItemStatus,
)
from src.services.storage.firestore.client import FirestoreClient


@dataclass(frozen=True)
class BatchAppendResult:
    code: str
    batch: TranscriptionBatch


class TranscriptionBatchUnavailable(ValueError):
    def __init__(self, result: str):
        super().__init__(result)
        self.result = result


_CREATION_TIME = TypeAdapter(datetime)


def _read_batch(data: dict[str, Any]) -> TranscriptionBatch:
    if data.get("purge_at") is None and data.get("created_at") is not None:
        try:
            _CREATION_TIME.validate_python(data["created_at"])
        except ValidationError:
            data = {**data, "created_at": None}
    return TranscriptionBatch.model_validate(data)


def _purge_content(batch: TranscriptionBatch) -> None:
    for item in batch.items:
        item.file_id = ""
        item.file_unique_id = ""
        item.transcript = None
        item.mime_type = None


def _expire(batch: TranscriptionBatch) -> None:
    _purge_content(batch)
    if batch.status in {
        TranscriptionBatchStatus.COLLECTING,
        TranscriptionBatchStatus.QUEUED,
        TranscriptionBatchStatus.PROCESSING,
    }:
        batch.status = TranscriptionBatchStatus.CANCELLED


def _record_progress(batch: TranscriptionBatch, now: datetime) -> None:
    batch.updated_at = now
    batch.purge_at = now + TRANSCRIPTION_BATCH_RETENTION


class TranscriptionBatchRepository:
    """Firestore-backed batch store with an in-memory fallback."""

    def __init__(self, client: FirestoreClient | None = None):
        self.client = client
        self.collection_name = get_settings().firestore_collection_transcription_batches
        self._store: dict[int, TranscriptionBatch] = {}
        self._locks: dict[int, asyncio.Lock] = {}

    def _lock(self, user_id: int) -> asyncio.Lock:
        return self._locks.setdefault(user_id, asyncio.Lock())

    async def get(self, user_id: int) -> TranscriptionBatch | None:
        if self.client and self.client.is_ready:
            snapshot = await asyncio.to_thread(
                self.client.collection(self.collection_name).document(str(user_id)).get
            )
            if snapshot.exists:
                return _read_batch(snapshot.to_dict())
            return None
        return self._store.get(user_id)

    async def _mutate(
        self,
        user_id: int,
        mutation: Callable[[TranscriptionBatch | None], TranscriptionBatch],
    ) -> TranscriptionBatch:
        client = self.client
        if client is not None and client.is_ready and firestore_module is not None:
            doc_ref = client.collection(self.collection_name).document(str(user_id))

            def run() -> TranscriptionBatch:
                transaction = client.raw_client.transaction()

                @firestore_module.transactional
                def apply(transaction):
                    snapshot = doc_ref.get(transaction=transaction)
                    current = _read_batch(snapshot.to_dict()) if snapshot.exists else None
                    updated = mutation(current)
                    data = updated.model_dump(mode="json", exclude={"purge_at"})
                    if updated.cleanup_deadline is not None:
                        data["purge_at"] = updated.cleanup_deadline
                    if "created_at" not in updated.model_fields_set:
                        data.pop("created_at", None)
                    transaction.set(doc_ref, data)
                    return updated

                return apply(transaction)

            return await asyncio.to_thread(run)

        async with self._lock(user_id):
            updated = mutation(self._store.get(user_id))
            self._store[user_id] = updated
            return updated

    async def _change(
        self,
        user_id: int,
        batch_id: str,
        mutation: Callable[[TranscriptionBatch], TranscriptionBatch],
    ) -> TranscriptionBatch:
        expired = False

        def guarded(current: TranscriptionBatch | None) -> TranscriptionBatch:
            nonlocal expired
            if current is None or current.batch_id != batch_id:
                raise TranscriptionBatchUnavailable("stale")
            expired = current.is_cleanup_expired
            if expired:
                _expire(current)
                return current
            return mutation(current)

        updated = await self._mutate(user_id, guarded)
        if expired:
            raise TranscriptionBatchUnavailable("expired")
        return updated

    async def check_active(self, user_id: int, batch_id: str) -> TranscriptionBatch:
        batch = await self.get(user_id)
        if batch is None or batch.batch_id != batch_id:
            raise TranscriptionBatchUnavailable("stale")
        if batch.is_cleanup_expired:
            return await self._change(user_id, batch_id, lambda current: current)
        return batch

    async def create_or_resume(
        self, user_id: int, chat_id: int, ttl_minutes: int
    ) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch | None) -> TranscriptionBatch:
            if (
                current
                and not current.is_cleanup_expired
                and not current.is_collecting_expired
                and current.status in {
                    TranscriptionBatchStatus.COLLECTING,
                    TranscriptionBatchStatus.QUEUED,
                    TranscriptionBatchStatus.PROCESSING,
                }
            ):
                return current
            now = datetime.now(timezone.utc)
            return TranscriptionBatch(
                user_id=user_id,
                chat_id=chat_id,
                created_at=now,
                updated_at=now,
                expires_at=now + timedelta(minutes=ttl_minutes),
                purge_at=now + TRANSCRIPTION_BATCH_RETENTION,
            )

        return await self._mutate(user_id, mutation)

    async def append_item(
        self,
        user_id: int,
        batch_id: str,
        item: TranscriptionBatchItem,
        *,
        max_items: int,
        max_duration_seconds: int,
        ttl_minutes: int,
    ) -> BatchAppendResult:
        result_code = "accepted"

        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            nonlocal result_code
            if current.status != TranscriptionBatchStatus.COLLECTING:
                result_code = "not_collecting"
                return current
            if current.is_collecting_expired:
                result_code = "expired"
                return current
            if any(existing.file_unique_id == item.file_unique_id for existing in current.items):
                result_code = "duplicate"
                return current
            if len(current.items) >= max_items:
                result_code = "full"
                return current
            if current.total_duration_seconds + item.duration_seconds > max_duration_seconds:
                result_code = "duration_limit"
                return current
            result_code = "accepted"
            current.items.append(item)
            current.items.sort(key=lambda value: value.message_id)
            for index, current_item in enumerate(current.items, start=1):
                current_item.index = index
            current.total_duration_seconds += item.duration_seconds
            _record_progress(current, datetime.now(timezone.utc))
            current.expires_at = current.updated_at + timedelta(minutes=ttl_minutes)
            return current

        batch = await self._change(user_id, batch_id, mutation)
        return BatchAppendResult(result_code, batch)

    async def clear(self, user_id: int, batch_id: str, ttl_minutes: int) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.status == TranscriptionBatchStatus.COLLECTING:
                current.items = []
                current.total_duration_seconds = 0
                current.updated_at = datetime.now(timezone.utc)
                current.expires_at = current.updated_at + timedelta(minutes=ttl_minutes)
            return current

        return await self._change(user_id, batch_id, mutation)

    async def cancel(self, user_id: int, batch_id: str) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.status == TranscriptionBatchStatus.COLLECTING:
                current.status = TranscriptionBatchStatus.CANCELLED
                current.items = []
                current.total_duration_seconds = 0
                current.updated_at = datetime.now(timezone.utc)
            return current

        return await self._change(user_id, batch_id, mutation)

    async def queue(self, user_id: int, batch_id: str) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.is_collecting_expired:
                return current
            if current.status == TranscriptionBatchStatus.COLLECTING and current.items:
                current.status = TranscriptionBatchStatus.QUEUED
                now = datetime.now(timezone.utc)
                if current.queued_at is None:
                    current.queued_at = now
                    _record_progress(current, now)
                else:
                    current.updated_at = now
            return current

        return await self._change(user_id, batch_id, mutation)

    async def restore_collecting(self, user_id: int, batch_id: str) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.status == TranscriptionBatchStatus.QUEUED:
                current.status = TranscriptionBatchStatus.COLLECTING
                current.updated_at = datetime.now(timezone.utc)
            return current

        return await self._change(user_id, batch_id, mutation)

    async def claim(self, user_id: int, batch_id: str) -> TranscriptionBatch | None:
        def mutation(batch: TranscriptionBatch) -> TranscriptionBatch:
            if batch.status == TranscriptionBatchStatus.QUEUED:
                batch.status = TranscriptionBatchStatus.PROCESSING
                _record_progress(batch, datetime.now(timezone.utc))
            return batch

        try:
            return await self._change(user_id, batch_id, mutation)
        except TranscriptionBatchUnavailable as exc:
            if exc.result == "stale":
                return None
            raise

    async def checkpoint_item(
        self,
        user_id: int,
        batch_id: str,
        index: int,
        *,
        transcript: str | None = None,
        error_code: str | None = None,
    ) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.status != TranscriptionBatchStatus.PROCESSING:
                return current
            for item in current.items:
                if item.index == index and item.status == TranscriptionItemStatus.PENDING:
                    item.status = (
                        TranscriptionItemStatus.COMPLETED
                        if transcript is not None
                        else TranscriptionItemStatus.FAILED
                    )
                    item.transcript = transcript
                    item.error_code = error_code
                    now = datetime.now(timezone.utc)
                    if transcript is not None:
                        _record_progress(current, now)
                    else:
                        current.updated_at = now
                    break
            return current

        return await self._change(user_id, batch_id, mutation)

    async def complete(self, user_id: int, batch_id: str) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.status != TranscriptionBatchStatus.PROCESSING:
                return current
            failed = sum(item.status == TranscriptionItemStatus.FAILED for item in current.items)
            completed = sum(item.status == TranscriptionItemStatus.COMPLETED for item in current.items)
            if completed == 0:
                current.status = TranscriptionBatchStatus.FAILED
            elif failed:
                current.status = TranscriptionBatchStatus.COMPLETED_WITH_ERRORS
            else:
                current.status = TranscriptionBatchStatus.COMPLETED
            current.completed_at = datetime.now(timezone.utc)
            current.updated_at = current.completed_at
            return current

        return await self._change(user_id, batch_id, mutation)

    async def mark_delivered_and_purge(
        self, user_id: int, batch_id: str
    ) -> TranscriptionBatch:
        def mutation(current: TranscriptionBatch) -> TranscriptionBatch:
            if current.delivered_at is not None:
                return current
            current.delivered_at = datetime.now(timezone.utc)
            current.updated_at = current.delivered_at
            _purge_content(current)
            return current

        return await self._change(user_id, batch_id, mutation)
