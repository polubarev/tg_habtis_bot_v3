import asyncio

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from telegram import Bot
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from src.config.settings import Settings, get_settings
from src.config.constants import MESSAGES_EN, MESSAGES_RU
from src.core.dependencies import (
    UserRepoDep,
    SettingsDep,
    verify_reminder_dispatch,
    verify_telegram_webhook,
    verify_transcription_dispatch,
)
from src.core.exceptions import ExternalTimeoutError, SheetAccessError, SheetWriteError
from src.core.logging import get_logger, setup_logging
from src.core.rate_limit import SlidingWindowRateLimiter
from functools import lru_cache
from datetime import datetime, time
from zoneinfo import ZoneInfo

from src.services.on_this_day import (
    assemble_payloads,
    compute_on_this_day_dates,
    format_on_this_day_message,
    should_autopush_skip_for_new_user,
)
from src.services.storage.firestore.transcription_batch_repo import TranscriptionBatchUnavailable
from src.services.storage.sheets.client import SheetsClient
from src.services.telegram.bot import TelegramBotService
from src.services.telegram.utils import (
    TELEGRAM_TEXT_CHUNK_SIZE,
    resolve_language,
    split_telegram_text,
    telegram_text_length,
)
from src.services.transcription.processor import RetryableBatchError, TranscriptionBatchProcessor
from src.services.reminders import (
    ReminderScheduleError,
    compute_due_date,
    parse_time_text,
    schedule_on_this_day_task,
    schedule_reminder_task,
    schedule_smart_nudges_task,
)

app = FastAPI(title="Habits & Diary Bot", version="0.1.0")
setup_logging()
logger = get_logger(__name__)


@lru_cache()
def get_dispatch_rate_limiter() -> SlidingWindowRateLimiter:
    """SEC-5: per-user limiter for /reminders/dispatch.

    Cloud Tasks schedules at most a handful of dispatches per user per day, so a
    low ceiling is generous for legitimate traffic while capping the damage from
    a replayed or leaked task request.
    """

    return SlidingWindowRateLimiter(
        get_settings().reminders_dispatch_rate_limit_per_minute,
        window_seconds=60,
    )


@lru_cache()
def get_bot_service_cached() -> TelegramBotService:
    """Singleton bot service to preserve session state across requests."""

    return TelegramBotService(get_settings())


def get_bot_service(_: Settings = Depends(get_settings)) -> TelegramBotService:
    return get_bot_service_cached()


@app.post("/transcriptions/dispatch")
async def transcriptions_dispatch(
    request: Request,
    bot_service: TelegramBotService = Depends(get_bot_service),
    _: bool = Depends(verify_transcription_dispatch),
) -> JSONResponse:
    payload = await request.json()
    user_id = payload.get("user_id")
    batch_id = payload.get("batch_id")
    if isinstance(user_id, str) and user_id.isdigit():
        user_id = int(user_id)
    if not isinstance(user_id, int) or not isinstance(batch_id, str) or not batch_id:
        return JSONResponse({"ok": False, "error": "invalid_payload"}, status_code=400)
    retry_header = request.headers.get("X-CloudTasks-TaskRetryCount", "0")
    retry_count = int(retry_header) if retry_header.isdigit() else 0
    repo = bot_service.deps.transcription_batch_repo()
    transcriber = bot_service.deps.whisper_client()
    if transcriber is None:
        try:
            await repo.check_active(user_id, batch_id)
        except TranscriptionBatchUnavailable as exc:
            return JSONResponse({"ok": True, "result": exc.result})
        return JSONResponse({"ok": False, "error": "transcriber_unavailable"}, status_code=503)
    processor = TranscriptionBatchProcessor(
        bot_service.settings,
        repo,
        transcriber,
        bot_service.deps.user_repo(),
    )
    try:
        result = await processor.process(user_id, batch_id, retry_count)
    except RetryableBatchError:
        return JSONResponse({"ok": False, "error": "retryable"}, status_code=503)
    return JSONResponse({"ok": True, "result": result})


@app.get("/health")
async def health() -> dict[str, str]:
    settings = get_settings()
    return {"status": "ok", "version": settings.app_version, "commit": settings.app_commit_sha}


@app.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    bot_service: TelegramBotService = Depends(get_bot_service),
    _: bool = Depends(verify_telegram_webhook),
) -> JSONResponse:
    payload = await request.json()
    await bot_service.handle_update(payload)
    return JSONResponse({"ok": True})


@app.post("/reminders/dispatch")
async def reminders_dispatch(
    request: Request,
    user_repo: UserRepoDep,
    settings: SettingsDep,
    _: bool = Depends(verify_reminder_dispatch),
) -> JSONResponse:
    payload = await request.json()
    user_id = payload.get("user_id")
    kind = payload.get("kind") or "daily"
    if isinstance(user_id, str) and user_id.isdigit():
        user_id = int(user_id)
    if not isinstance(user_id, int):
        return JSONResponse({"ok": False, "error": "user_id_missing"}, status_code=400)
    if not get_dispatch_rate_limiter().allow(user_id):
        logger.warning("reminder_dispatch_rate_limited", user_id=user_id, kind=kind)
        return JSONResponse({"ok": False, "error": "rate_limited"}, status_code=429)
    profile = await user_repo.get_by_telegram_id(user_id)
    if not profile:
        return JSONResponse({"ok": True, "skipped": "no_profile"})

    bot_token = settings.get_telegram_bot_token()
    if not bot_token:
        return JSONResponse({"ok": False, "error": "bot_token_missing"}, status_code=500)

    lang = resolve_language(profile)
    now_local = datetime.now(ZoneInfo(profile.timezone))

    if kind == "on_this_day":
        if not profile.on_this_day_enabled or not profile.on_this_day_time:
            return JSONResponse({"ok": True, "skipped": "disabled"})

        reminder_time = parse_time_text(profile.on_this_day_time)
        if not reminder_time:
            return JSONResponse({"ok": True, "skipped": "invalid_time"})

        msgs = MESSAGES_RU if lang == "ru" else MESSAGES_EN
        today_local = now_local.date()

        sent = False
        if should_autopush_skip_for_new_user(today_local, profile.created_at):
            pass  # Less than a year of history — skip send, just reschedule.
        elif not profile.sheet_id:
            pass  # No sheet connected — skip send.
        else:
            target_dates = compute_on_this_day_dates(today_local)
            if target_dates:
                sheets_client = SheetsClient(settings.google_credentials_path)
                try:
                    habits_entries, dreams_entries, thoughts_entries, reflection_entries = await asyncio.wait_for(
                        asyncio.gather(
                            sheets_client.get_habit_entries_for_dates(profile.sheet_id, target_dates),
                            sheets_client.get_dream_entries_for_dates(profile.sheet_id, target_dates),
                            sheets_client.get_thought_entries_for_dates(profile.sheet_id, target_dates),
                            sheets_client.get_reflection_entries_for_dates(profile.sheet_id, target_dates),
                        ),
                        timeout=settings.sheets_timeout_seconds,
                    )
                except (SheetAccessError, SheetWriteError, ExternalTimeoutError, asyncio.TimeoutError):
                    habits_entries = dreams_entries = thoughts_entries = reflection_entries = []
                payloads = assemble_payloads(
                    target_dates,
                    habits_entries,
                    dreams_entries,
                    thoughts_entries,
                    reflection_entries,
                )
                if payloads:
                    text = format_on_this_day_message(today_local, payloads, lang)
                    try:
                        bot = Bot(token=bot_token)
                        if telegram_text_length(text) > TELEGRAM_TEXT_CHUNK_SIZE:
                            for chunk in split_telegram_text(text):
                                await bot.send_message(chat_id=user_id, text=chunk)
                        else:
                            try:
                                await bot.send_message(chat_id=user_id, text=text, parse_mode=ParseMode.MARKDOWN)
                            except BadRequest:
                                try:
                                    await bot.send_message(
                                        chat_id=user_id,
                                        text=text.replace("_", "\\_"),
                                        parse_mode=ParseMode.MARKDOWN,
                                    )
                                except BadRequest:
                                    await bot.send_message(chat_id=user_id, text=text)
                        sent = True
                    except TelegramError as exc:
                        return JSONResponse({"ok": False, "error": str(exc)}, status_code=500)

        try:
            profile.on_this_day_task_name = schedule_on_this_day_task(
                settings,
                user_id,
                reminder_time,
                profile.timezone,
                profile.on_this_day_task_name,
            )
        except ReminderScheduleError:
            profile.on_this_day_task_name = None
            await user_repo.update(profile)
            return JSONResponse({"ok": True, "schedule": "failed", "sent": sent})

        await user_repo.update(profile)
        return JSONResponse({"ok": True, "sent": sent})

    if kind == "smart_nudge":
        if not profile.smart_nudges_enabled or not profile.smart_nudges_times:
            return JSONResponse({"ok": True, "skipped": "smart_nudges_disabled"})
        rollover = parse_time_text(profile.smart_nudges_rollover_time) or time(12, 0)
        due = compute_due_date(now_local, rollover)
        due_iso = due.isoformat()
        if profile.last_habits_logged_for_date == due_iso:
            should_send = False
        else:
            should_send = True

        if should_send:
            is_yesterday = due < now_local.date()
            msgs = MESSAGES_RU if lang == "ru" else MESSAGES_EN
            text = msgs["smart_nudge_missing_yesterday"] if is_yesterday else msgs["smart_nudge_missing_today"]
            markup = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            msgs["smart_nudge_log_now"],
                            callback_data=f"habits_date:{due_iso}",
                        ),
                        InlineKeyboardButton(
                            msgs["smart_nudge_disable"],
                            callback_data="smart_nudges:disable",
                        ),
                    ]
                ]
            )
            try:
                bot = Bot(token=bot_token)
                await bot.send_message(chat_id=user_id, text=text, reply_markup=markup)
            except TelegramError as exc:
                return JSONResponse({"ok": False, "error": str(exc)}, status_code=500)

        try:
            task_name = schedule_smart_nudges_task(
                settings=settings,
                user_id=user_id,
                timezone_name=profile.timezone,
                times=profile.smart_nudges_times,
                rollover_time=profile.smart_nudges_rollover_time,
                last_habits_logged_for_date=profile.last_habits_logged_for_date,
            )
            profile.smart_nudges_task_name = task_name
        except ReminderScheduleError:
            profile.smart_nudges_task_name = None
            await user_repo.update(profile)
            return JSONResponse({"ok": True, "schedule": "failed"})

        await user_repo.update(profile)
        return JSONResponse({"ok": True, "sent": should_send})

    if not profile.reminder_enabled or not profile.reminder_time:
        return JSONResponse({"ok": True, "skipped": "disabled"})

    reminder_time = parse_time_text(profile.reminder_time)
    if not reminder_time:
        return JSONResponse({"ok": True, "skipped": "invalid_time"})

    try:
        bot = Bot(token=bot_token)
        text = MESSAGES_RU["reminder_message"] if lang == "ru" else MESSAGES_EN["reminder_message"]
        await bot.send_message(chat_id=user_id, text=text)
    except TelegramError as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=500)

    try:
        task_name = schedule_reminder_task(
            settings,
            user_id,
            reminder_time,
            profile.timezone,
        )
        profile.reminder_task_name = task_name
    except ReminderScheduleError:
        profile.reminder_task_name = None
        await user_repo.update(profile)
        return JSONResponse({"ok": True, "schedule": "failed"})

    await user_repo.update(profile)
    return JSONResponse({"ok": True})
