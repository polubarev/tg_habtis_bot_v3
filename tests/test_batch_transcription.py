import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from src.models import transcription_batch as batch_module
from src.models.transcription_batch import (
    TranscriptionBatch,
    TranscriptionBatchItem,
    TranscriptionItemStatus,
    TranscriptionMediaType,
)
from src.config.settings import Settings
from src.models.session import ConversationState
from src.models.session import SessionData
from src.services.storage.firestore import transcription_batch_repo as repo_module
from src.services.storage.firestore.transcription_batch_repo import TranscriptionBatchRepository
from src.services.telegram.handlers.router import route_media
from src.services.telegram.handlers.transcription import (
    _submit_batch,
    extract_supported_media,
    transcription_command,
)
from src.services.transcription.processor import format_batch_result, split_result_text
from src.services.transcription import processor as processor_module
from src.services.transcription.interfaces import TranscriptionResult
from src.services.transcription.processor import RetryableBatchError, TranscriptionBatchProcessor
from src.core.exceptions import ExternalTimeoutError
from src.services.transcription.scheduler import build_transcription_dispatch_url


def _item(unique_id: str, duration: int = 10) -> TranscriptionBatchItem:
    return TranscriptionBatchItem(
        message_id=int(unique_id.strip("f") or "1"),
        file_id=f"file-{unique_id}",
        file_unique_id=unique_id,
        media_type=TranscriptionMediaType.VOICE,
        file_format="ogg",
        file_size=100,
        duration_seconds=duration,
    )


@pytest.mark.asyncio
async def test_concurrent_appends_keep_all_items_in_order():
    repo = TranscriptionBatchRepository()
    batch = await repo.create_or_resume(1, 10, 60)

    results = await asyncio.gather(
        *(
            repo.append_item(
                1,
                batch.batch_id,
                _item(str(index)),
                max_items=10,
                max_duration_seconds=3600,
                ttl_minutes=60,
            )
            for index in range(1, 11)
        )
    )

    stored = await repo.get(1)
    assert stored is not None
    assert all(result.code == "accepted" for result in results)
    assert len(stored.items) == 10
    assert [item.index for item in stored.items] == list(range(1, 11))


@pytest.mark.asyncio
async def test_duplicate_and_duration_limit_do_not_change_batch():
    repo = TranscriptionBatchRepository()
    batch = await repo.create_or_resume(2, 20, 60)
    first = await repo.append_item(
        2,
        batch.batch_id,
        _item("1", 3500),
        max_items=10,
        max_duration_seconds=3600,
        ttl_minutes=60,
    )
    duplicate = await repo.append_item(
        2,
        batch.batch_id,
        _item("1", 10),
        max_items=10,
        max_duration_seconds=3600,
        ttl_minutes=60,
    )
    too_long = await repo.append_item(
        2,
        batch.batch_id,
        _item("2", 101),
        max_items=10,
        max_duration_seconds=3600,
        ttl_minutes=60,
    )

    assert first.code == "accepted"
    assert duplicate.code == "duplicate"
    assert too_long.code == "duration_limit"
    stored = await repo.get(2)
    assert stored is not None
    assert len(stored.items) == 1


@pytest.mark.parametrize(
    ("attribute", "expected_type", "expected_format"),
    [
        ("voice", TranscriptionMediaType.VOICE, "ogg"),
        ("audio", TranscriptionMediaType.AUDIO, "m4a"),
        ("video", TranscriptionMediaType.VIDEO, "mp4"),
        ("video_note", TranscriptionMediaType.VIDEO_NOTE, "mp4"),
    ],
)
def test_extract_supported_media(attribute, expected_type, expected_format):
    media = SimpleNamespace(
        file_id="secret-file-id",
        file_unique_id="stable-id",
        file_name="recording.m4a" if attribute == "audio" else None,
        mime_type="audio/mp4" if attribute == "audio" else None,
        file_size=123,
        duration=12,
    )
    message = SimpleNamespace(voice=None, audio=None, video=None, video_note=None)
    setattr(message, attribute, media)

    result = extract_supported_media(message)

    assert result is not None
    assert result.media_type == expected_type
    assert result.file_format == expected_format
    assert not hasattr(result, "forward_origin")


def test_format_result_preserves_order_and_marks_failures():
    batch = TranscriptionBatch(user_id=1, chat_id=1)
    second = _item("2")
    second.index = 2
    second.status = TranscriptionItemStatus.FAILED
    first = _item("1")
    first.index = 1
    first.status = TranscriptionItemStatus.COMPLETED
    first.transcript = "Hello world"
    batch.items = [second, first]

    text = format_batch_result(batch, "en")

    assert text.index("1. Voice") < text.index("2. Voice")
    assert "Hello world" in text
    assert "could not be transcribed" in text


def test_split_result_text_respects_limit():
    chunks = split_result_text("paragraph\n\n" * 100, limit=100)
    assert len(chunks) > 3
    assert all(len(chunk) <= 100 for chunk in chunks)


def test_dispatch_url_replaces_telegram_webhook_suffix():
    assert (
        build_transcription_dispatch_url("https://example.test/telegram/webhook")
        == "https://example.test/transcriptions/dispatch"
    )


def test_aware_session_expiry_does_not_raise():
    future = datetime.now(timezone.utc) + timedelta(minutes=5)
    past = datetime.now(timezone.utc) - timedelta(minutes=5)

    assert SessionData(user_id=1, expires_at=future).is_expired() is False
    assert SessionData(user_id=1, expires_at=past).is_expired() is True


def test_aware_batch_expiry_does_not_raise():
    batch = TranscriptionBatch(
        user_id=1,
        chat_id=1,
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
    )
    assert batch.is_collecting_expired is True


class _SessionRepo:
    def __init__(self):
        self.value = None

    async def get(self, user_id):
        return self.value

    async def save(self, session):
        self.value = session


class _Scheduler:
    def __init__(self):
        self.calls = []

    async def enqueue(self, user_id, batch_id):
        self.calls.append((user_id, batch_id))
        return "task"


class _Deps:
    def __init__(self):
        self.settings = Settings(
            transcription_max_items=10,
            transcription_max_duration_seconds=3600,
        )
        self.sessions = _SessionRepo()
        self.batches = TranscriptionBatchRepository()
        self.scheduler = _Scheduler()

    def session_repo(self):
        return self.sessions

    def transcription_batch_repo(self):
        return self.batches

    def transcription_scheduler(self):
        return self.scheduler

    def user_repo(self):
        return None


class _Message:
    def __init__(self, message_id=1, voice=None):
        self.message_id = message_id
        self.voice = voice
        self.audio = None
        self.video = None
        self.video_note = None
        self.replies = []

    async def reply_text(self, text, **kwargs):
        self.replies.append((text, kwargs))


def _context(deps):
    return SimpleNamespace(application=SimpleNamespace(bot_data={"deps": deps}))


def _update(message):
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=42),
        effective_chat=SimpleNamespace(id=42),
        message=message,
    )


@pytest.mark.asyncio
async def test_tenth_item_queues_automatically_and_resets_session():
    deps = _Deps()
    context = _context(deps)
    await transcription_command(_update(_Message()), context)

    for index in range(1, 11):
        voice = SimpleNamespace(
            file_id=f"file-{index}",
            file_unique_id=f"unique-{index}",
            file_size=100,
            duration=10,
            mime_type="audio/ogg",
        )
        message = _Message(message_id=index, voice=voice)
        await route_media(_update(message), context)
        assert message.replies

    assert len(deps.scheduler.calls) == 1
    assert deps.sessions.value is not None
    assert deps.sessions.value.state == ConversationState.IDLE


class _TelegramFile:
    file_size = 100

    async def download_as_bytearray(self):
        return bytearray(b"audio")


class _Bot:
    def __init__(self):
        self.messages = []
        self.documents = []

    async def get_file(self, file_id):
        return _TelegramFile()

    async def send_message(self, chat_id, text):
        self.messages.append((chat_id, text))

    async def send_document(self, chat_id, document, filename):
        self.documents.append((chat_id, filename))


class _UserRepo:
    async def get_by_telegram_id(self, user_id):
        return SimpleNamespace(language="en")


class _Transcriber:
    def __init__(self, fail_once=False):
        self.calls = 0
        self.fail_once = fail_once

    async def transcribe(self, data, format="ogg"):
        self.calls += 1
        if self.fail_once and self.calls == 1:
            raise ExternalTimeoutError("temporary")
        return TranscriptionResult(text="checkpointed transcript")


@pytest.mark.asyncio
async def test_processor_retries_pending_item_then_purges_content(monkeypatch):
    repo = TranscriptionBatchRepository()
    batch = await repo.create_or_resume(99, 99, 60)
    await repo.append_item(
        99,
        batch.batch_id,
        _item("9"),
        max_items=10,
        max_duration_seconds=3600,
        ttl_minutes=60,
    )
    await repo.queue(99, batch.batch_id)
    bot = _Bot()
    monkeypatch.setattr(processor_module, "Bot", lambda token: bot)
    transcriber = _Transcriber(fail_once=True)
    settings = Settings(
        telegram_bot_token="test-token",
        operation_timeout_seconds=5,
        transcription_task_max_attempts=5,
    )
    processor = TranscriptionBatchProcessor(settings, repo, transcriber, _UserRepo())

    with pytest.raises(RetryableBatchError):
        await processor.process(99, batch.batch_id, retry_count=0)

    pending = await repo.get(99)
    assert pending is not None
    assert pending.items[0].status == TranscriptionItemStatus.PENDING

    assert await processor.process(99, batch.batch_id, retry_count=1) == "delivered"
    delivered = await repo.get(99)
    assert delivered is not None
    assert delivered.delivered_at is not None
    assert delivered.items[0].file_id == ""
    assert delivered.items[0].transcript is None
    assert transcriber.calls == 2
    assert "checkpointed transcript" in bot.messages[0][1]


class _BatchDocument:
    """One synthetic Firestore document. Exercise the repository's real serialization."""

    is_ready = True

    def __init__(self):
        self.raw_client = self
        self.data = None

    def collection(self, name):
        return self

    def document(self, key):
        return self

    def transaction(self):
        return self

    def get(self, transaction=None):
        return SimpleNamespace(exists=self.data is not None, to_dict=lambda: self.data)

    def set(self, ref, data):
        self.data = data


@pytest.fixture
def batch_env(monkeypatch):
    class Clock(datetime):
        current = datetime(2026, 1, 1, tzinfo=timezone.utc)

        @classmethod
        def now(cls, tz=None):
            return cls.current.astimezone(tz) if tz else cls.current.replace(tzinfo=None)

    for module in (repo_module, batch_module, processor_module):
        monkeypatch.setattr(module, "datetime", Clock, raising=False)
    monkeypatch.setattr(repo_module, "firestore_module", SimpleNamespace(transactional=lambda f: f))
    doc = _BatchDocument()
    repo = TranscriptionBatchRepository(doc)
    bot = _Bot()
    monkeypatch.setattr(processor_module, "Bot", lambda token: bot)
    transcriber = _Transcriber()
    worker = TranscriptionBatchProcessor(
        Settings(telegram_bot_token="synthetic"), repo, transcriber, _UserRepo()
    )
    return SimpleNamespace(
        clock=Clock, doc=doc, repo=repo, worker=worker, bot=bot, transcriber=transcriber
    )


async def _append(repo, batch_id, index):
    return await repo.append_item(
        1, batch_id, _item(str(index)), max_items=10, max_duration_seconds=3600, ttl_minutes=60
    )


async def _queue_pair(env):
    batch = await env.repo.create_or_resume(1, 1, 60)
    await _append(env.repo, batch.batch_id, 1)
    await _append(env.repo, batch.batch_id, 2)
    await env.repo.queue(1, batch.batch_id)
    return batch.batch_id


@pytest.mark.asyncio
async def test_only_progress_renews_native_cleanup_timestamp(batch_env):
    env = batch_env
    repo, clock = env.repo, env.clock
    batch = await repo.create_or_resume(1, 1, 60)
    key = batch.batch_id
    day = timedelta(hours=24)
    assert env.doc.data["purge_at"] == clock.current + day
    assert batch.expires_at == clock.current + timedelta(hours=1)
    clock.current += timedelta(minutes=1)
    await _append(repo, key, 1)
    await _append(repo, key, 2)
    deadline = clock.current + day
    assert env.doc.data["purge_at"] == deadline
    clock.current += timedelta(minutes=1)
    assert (await _append(repo, key, 2)).code == "duplicate"
    assert env.doc.data["purge_at"] == deadline
    await repo.queue(1, key)
    assert env.doc.data["purge_at"] == clock.current + day
    clock.current += timedelta(hours=2)  # The separate collection deadline has passed.
    await repo.claim(1, key)
    deadline = clock.current + day
    assert env.doc.data["purge_at"] == deadline
    clock.current += timedelta(hours=1)
    await repo.claim(1, key)
    await repo.checkpoint_item(1, key, 1, error_code="bad_media")
    assert env.doc.data["purge_at"] == deadline
    await repo.checkpoint_item(1, key, 2, transcript="kept")
    deadline = clock.current + day
    assert env.doc.data["purge_at"] == deadline
    clock.current += timedelta(hours=1)
    await repo.checkpoint_item(1, key, 2, transcript="duplicate")
    assert env.doc.data["purge_at"] == deadline
    assert env.doc.data["items"][1]["transcript"] == "kept"


@pytest.mark.asyncio
async def test_interruption_after_checkpoint_resumes_only_pending_item(batch_env):
    env = batch_env
    key = await _queue_pair(env)
    await env.repo.claim(1, key)
    await env.repo.checkpoint_item(1, key, 1, transcript="first result")
    env.clock.current += timedelta(hours=23)
    assert await env.worker.process(1, key, retry_count=1) == "delivered"
    assert env.transcriber.calls == 1
    assert "first result" in env.bot.messages[0][1]
    assert env.doc.data["purge_at"] == env.clock.current + timedelta(hours=24)
    assert all(not i["file_id"] and not i["transcript"] for i in env.doc.data["items"])
    assert await env.worker.process(1, key) == "already_delivered"
    assert len(env.bot.messages) == 1


@pytest.mark.asyncio
async def test_expired_dispatch_cleans_content_and_cannot_touch_new_batch(batch_env):
    env = batch_env
    key = await _queue_pair(env)
    await env.repo.claim(1, key)
    await env.repo.checkpoint_item(1, key, 1, transcript="expired")
    env.clock.current = env.doc.data["purge_at"]
    assert await env.worker.process(1, key) == "expired"
    assert not env.bot.messages and env.transcriber.calls == 0
    assert all(
        not i["file_id"] and not i["file_unique_id"] and not i["transcript"]
        for i in env.doc.data["items"]
    )
    new = await env.repo.create_or_resume(1, 1, 60)
    assert new.batch_id != key
    await _append(env.repo, new.batch_id, 3)
    saved = env.doc.data
    assert await env.worker.process(1, key) == "stale"
    assert env.doc.data == saved
    env.doc.data = None  # Firestore TTL has removed the document.
    assert await env.worker.process(1, key) == "stale"
    assert env.doc.data is None


@pytest.mark.asyncio
async def test_late_provider_result_is_discarded_at_expiry(batch_env, monkeypatch):
    env = batch_env
    key = await _queue_pair(env)

    async def late_result(data, format):
        env.clock.current = env.doc.data["purge_at"]
        return TranscriptionResult(text="late transcript")

    monkeypatch.setattr(env.transcriber, "transcribe", late_result)
    assert await env.worker.process(1, key) == "expired"
    assert not env.bot.messages
    assert all(not i["transcript"] and not i["file_id"] for i in env.doc.data["items"])


@pytest.mark.asyncio
async def test_legacy_processing_uses_creation_time_instead_of_retry_time(batch_env):
    env = batch_env
    key = await _queue_pair(env)
    await env.repo.claim(1, key)
    env.doc.data.pop("purge_at")
    deadline = env.clock.current + timedelta(hours=24)
    env.clock.current += timedelta(hours=20)
    env.doc.data["updated_at"] = env.clock.current.isoformat()
    await env.repo.claim(1, key)
    assert env.doc.data["purge_at"] == deadline
    env.clock.current = deadline
    replacement = await env.repo.create_or_resume(1, 1, 60)
    assert replacement.batch_id != key and not replacement.items


@pytest.mark.asyncio
@pytest.mark.parametrize("creation", [None, "not-a-date"])
async def test_unknown_legacy_age_needs_real_progress(batch_env, creation):
    env = batch_env
    key = await _queue_pair(env)
    await env.repo.claim(1, key)
    env.doc.data.pop("purge_at")
    if creation is None:
        env.doc.data.pop("created_at")
    else:
        env.doc.data["created_at"] = creation
    await env.repo.claim(1, key)
    assert env.doc.data.get("purge_at") is None
    assert env.doc.data.get("created_at") is None
    await env.repo.checkpoint_item(1, key, 1, transcript="new progress")
    assert env.doc.data["purge_at"] == env.clock.current + timedelta(hours=24)


@pytest.mark.asyncio
async def test_delivery_failure_does_not_extend_deadline_and_final_failure_purges(
    batch_env, monkeypatch
):
    env = batch_env
    key = await _queue_pair(env)

    async def fail_send(chat_id, text):
        raise processor_module.NetworkError("unavailable")

    monkeypatch.setattr(env.bot, "send_message", fail_send)
    with pytest.raises(RetryableBatchError):
        await env.worker.process(1, key)
    deadline = env.doc.data["purge_at"]
    assert all(i["transcript"] for i in env.doc.data["items"])
    env.clock.current += timedelta(hours=3)
    final_retry = env.worker.settings.transcription_task_max_attempts - 1
    assert await env.worker.process(1, key, retry_count=final_retry) == "delivery_failed"
    assert env.doc.data["purge_at"] == deadline
    assert all(not i["transcript"] and not i["file_id"] for i in env.doc.data["items"])


@pytest.mark.asyncio
async def test_expired_dispatch_acknowledged_even_when_transcriber_offline(batch_env):
    from src.main import transcriptions_dispatch

    env = batch_env
    key = await _queue_pair(env)

    async def payload():
        return {"user_id": 1, "batch_id": key}

    request = SimpleNamespace(json=payload, headers={})
    deps = SimpleNamespace(transcription_batch_repo=lambda: env.repo, whisper_client=lambda: None)
    service = SimpleNamespace(deps=deps)
    assert (await transcriptions_dispatch(request, service)).status_code == 503
    env.clock.current = env.doc.data["purge_at"]
    response = await transcriptions_dispatch(request, service)
    assert response.status_code == 200
    assert b'"expired"' in response.body
    assert all(not i["file_id"] for i in env.doc.data["items"])


@pytest.mark.asyncio
async def test_replacement_during_transcription_is_not_overwritten(batch_env, monkeypatch):
    env = batch_env
    key = await _queue_pair(env)

    async def replace_before_return(data, format):
        env.clock.current = env.doc.data["purge_at"]
        replacement = await env.repo.create_or_resume(1, 1, 60)
        await _append(env.repo, replacement.batch_id, 3)
        return TranscriptionResult(text="old result")

    monkeypatch.setattr(env.transcriber, "transcribe", replace_before_return)
    assert await env.worker.process(1, key) == "stale"
    assert not env.bot.messages
    new = await env.repo.get(1)
    assert new.batch_id != key
    assert [(i.file_id, i.transcript) for i in new.items] == [("file-3", None)]


@pytest.mark.asyncio
async def test_expired_submit_exits_collection_without_resetting_next_session(batch_env):
    deps = _Deps()
    deps.batches = batch_env.repo
    context, update = _context(deps), _update(_Message())
    await transcription_command(update, context)
    key = deps.sessions.value.temp_data["transcription_batch_id"]
    batch_env.clock.current = batch_env.doc.data["purge_at"]
    assert not await _submit_batch(update, context, key)
    assert deps.sessions.value.state == ConversationState.IDLE
    await transcription_command(update, context)
    replacement = deps.sessions.value.temp_data["transcription_batch_id"]
    assert replacement != key
    assert not await _submit_batch(update, context, key)
    assert deps.sessions.value.state == ConversationState.TRANSCRIPTION_COLLECTING
    assert deps.sessions.value.temp_data["transcription_batch_id"] == replacement
    assert not deps.scheduler.calls


@pytest.mark.asyncio
@pytest.mark.parametrize("media_type", ["video", "video_note"])
async def test_video_in_explicit_batch_is_collected(media_type):
    deps = _Deps()
    context = _context(deps)
    await transcription_command(_update(_Message()), context)
    media = SimpleNamespace(
        file_id="video-file", file_unique_id="video-unique", file_size=100,
        duration=10, mime_type="video/mp4",
    )
    message = _Message(message_id=22)
    setattr(message, media_type, media)

    await route_media(_update(message), context)

    batch = await deps.batches.get(42)
    assert batch is not None
    assert len(batch.items) == 1
    assert batch.items[0].media_type.value == media_type
    assert deps.scheduler.calls == []
