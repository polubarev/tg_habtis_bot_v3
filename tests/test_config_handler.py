from datetime import datetime, timedelta, timezone
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.config.constants import MESSAGES_EN
from src.core.exceptions import SheetAccessError
from src.models.session import ConversationState, SessionData, SheetLinkChallenge
from src.models.user import UserProfile
from src.services.storage.firestore.user_repo import UserRepository
from src.services.telegram.handlers import config as config_module
from src.services.telegram.handlers.config import handle_config_text, handle_reset_confirm


class FakeSessionRepo:
    def __init__(self, session: SessionData):
        self._session = session

    async def get(self, user_id: int):
        return self._session

    async def save(self, session: SessionData) -> None:
        self._session = session

    async def delete(self, user_id: int) -> None:
        if self._session.user_id == user_id:
            self._session = None


class FakeDeps:
    def __init__(self, session_repo: FakeSessionRepo, user_repo=None, sheets_client=None):
        self._session_repo = session_repo
        self._user_repo = user_repo
        self._sheets_client = sheets_client

    def session_repo(self):
        return self._session_repo

    def user_repo(self):
        return self._user_repo

    def sheets_client(self):
        return self._sheets_client


class FakeUserRepo:
    def __init__(self, profile: UserProfile | None = None, sheet_owners=None):
        self.profile = profile
        self.updated: list[UserProfile] = []
        self.deleted: list[int] = []
        # sheet_id -> profile already holding it (SEC-1 ownership check)
        self.sheet_owners: dict[str, UserProfile] = sheet_owners or {}
        self.find_by_sheet_id_error: Exception | None = None

    async def get_by_telegram_id(self, _user_id: int):
        return self.profile

    async def find_by_sheet_id(self, sheet_id: str):
        if self.find_by_sheet_id_error is not None:
            raise self.find_by_sheet_id_error
        return self.sheet_owners.get(sheet_id)

    async def update(self, profile: UserProfile) -> None:
        self.profile = profile
        self.updated.append(profile.model_copy(deep=True))

    async def bind_sheet(self, profile: UserProfile) -> bool:
        await self.update(profile)
        return True

    async def delete(self, user_id: int) -> bool:
        self.deleted.append(user_id)
        self.profile = None
        return True


class FailingSheetsClient:
    async def ensure_tabs(self, _sheet_id: str) -> None:
        raise SheetAccessError("denied")


@pytest.mark.asyncio
async def test_handle_config_text_invalid_sheet_reply():
    session = SessionData(user_id=123, state=ConversationState.CONFIG_AWAITING_SHEET_URL)
    session_repo = FakeSessionRepo(session)
    context = SimpleNamespace(application=SimpleNamespace(bot_data={"deps": FakeDeps(session_repo)}))
    message = SimpleNamespace(text="not a sheet", reply_text=AsyncMock())
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=123, username="user"),
        effective_chat=SimpleNamespace(type="private"),
        message=message,
    )

    handled = await handle_config_text(update, context)

    assert handled is True
    message.reply_text.assert_awaited_once_with(MESSAGES_EN["sheet_url_invalid"])
    assert session_repo._session.state == ConversationState.CONFIG_AWAITING_SHEET_URL


@pytest.mark.asyncio
async def test_handle_config_text_does_not_persist_sheet_before_validation_success():
    session = SessionData(user_id=123, state=ConversationState.CONFIG_AWAITING_SHEET_URL)
    session_repo = FakeSessionRepo(session)
    user_repo = FakeUserRepo(
        UserProfile(
            telegram_user_id=123,
            telegram_username="user",
            sheet_id=VICTIM_SHEET_ID,
            sheet_url=f"https://docs.google.com/spreadsheets/d/{VICTIM_SHEET_ID}",
            sheets_validated=True,
            language="en",
        )
    )
    user_repo.sheet_owners[VICTIM_SHEET_ID] = user_repo.profile
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(session_repo, user_repo, FailingSheetsClient())}
        )
    )
    message = SimpleNamespace(
        text="https://docs.google.com/spreadsheets/d/1AbCDefGh1234567890xYz987654321/edit",
        reply_text=AsyncMock(),
    )
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=123, username="user"),
        effective_chat=SimpleNamespace(type="private"),
        message=message,
    )

    handled = await handle_config_text(update, context)

    assert handled is True
    assert user_repo.profile is not None
    assert user_repo.profile.sheet_id == VICTIM_SHEET_ID
    assert user_repo.profile.sheets_validated is True
    assert user_repo.updated == []
    message.reply_text.assert_any_await(MESSAGES_EN["sheet_permission_error"])


class RecordingSheetsClient:
    def __init__(self) -> None:
        self.ensure_tabs_calls: list[str] = []
        self.read_link_challenge = AsyncMock(return_value="")

    async def ensure_tabs(self, sheet_id: str) -> None:
        self.ensure_tabs_calls.append(sheet_id)


VICTIM_SHEET_ID = "1AbCDefGh1234567890xYz987654321"


def _assert_replied_saved(message) -> None:
    """The saved reply may carry a base-link notice appended to it."""

    assert any(
        call.args and str(call.args[0]).startswith(MESSAGES_EN["sheet_saved"])
        for call in message.reply_text.await_args_list
    ), f"no 'sheet saved' reply found in {message.reply_text.await_args_list}"


def _config_update(user_id: int, sheet_id: str):
    message = SimpleNamespace(
        text=f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit",
        reply_text=AsyncMock(),
    )
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id, username="attacker"),
        effective_chat=SimpleNamespace(type="private"),
        message=message,
    )
    return update, message


@pytest.mark.asyncio
async def test_config_rejects_sheet_owned_by_another_user():
    """SEC-1: a sheet already bound to another account cannot be claimed."""

    victim = UserProfile(telegram_user_id=111, sheet_id=VICTIM_SHEET_ID, language="en")
    attacker_profile = UserProfile(telegram_user_id=222, language="en")
    session = SessionData(user_id=222, state=ConversationState.CONFIG_AWAITING_SHEET_URL)
    session_repo = FakeSessionRepo(session)
    user_repo = FakeUserRepo(attacker_profile, sheet_owners={VICTIM_SHEET_ID: victim})
    sheets_client = RecordingSheetsClient()
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(session_repo, user_repo, sheets_client)}
        )
    )
    update, message = _config_update(222, VICTIM_SHEET_ID)

    handled = await handle_config_text(update, context)

    assert handled is True
    message.reply_text.assert_any_await(MESSAGES_EN["sheet_already_claimed"])
    assert user_repo.updated == []
    assert user_repo.profile.sheet_id is None
    # The victim's sheet must not be touched at all — ensure_tabs creates tabs.
    assert sheets_client.ensure_tabs_calls == []


@pytest.mark.asyncio
async def test_config_allows_rebinding_your_own_sheet():
    """Re-sending your own sheet is a no-op re-bind, not a hijack."""

    owner = UserProfile(telegram_user_id=333, sheet_id=VICTIM_SHEET_ID, language="en")
    session = SessionData(user_id=333, state=ConversationState.CONFIG_AWAITING_SHEET_URL)
    session_repo = FakeSessionRepo(session)
    user_repo = FakeUserRepo(owner, sheet_owners={VICTIM_SHEET_ID: owner})
    sheets_client = RecordingSheetsClient()
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(session_repo, user_repo, sheets_client)}
        )
    )
    update, message = _config_update(333, VICTIM_SHEET_ID)

    handled = await handle_config_text(update, context)

    assert handled is True
    _assert_replied_saved(message)
    assert user_repo.profile.sheet_id == VICTIM_SHEET_ID
    assert sheets_client.ensure_tabs_calls == [VICTIM_SHEET_ID]


@pytest.mark.asyncio
async def test_config_binds_unclaimed_sheet_only_after_edit_proof(monkeypatch):
    profile = UserProfile(telegram_user_id=444, language="en")
    session = SessionData(user_id=444, state=ConversationState.CONFIG_AWAITING_SHEET_URL)
    session_repo = FakeSessionRepo(session)
    user_repo = FakeUserRepo(profile)
    sheets_client = RecordingSheetsClient()
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(session_repo, user_repo, sheets_client)}
        )
    )
    update, message = _config_update(444, VICTIM_SHEET_ID)
    monkeypatch.setattr(config_module, "token_hex", lambda size: "a" * (size * 2))
    code = f"habits-{'a' * 48}"

    assert await handle_config_text(update, context)
    prompt = MESSAGES_EN["sheet_link_challenge"].format(code=code)
    message.reply_text.assert_awaited_once_with(prompt)
    assert user_repo.profile.sheet_id is None
    assert user_repo.updated == []
    assert sheets_client.ensure_tabs_calls == []
    sheets_client.read_link_challenge.assert_not_awaited()
    assert session.pending_sheet_link is not None
    assert session.pending_sheet_link.code_digest == sha256(code.encode()).hexdigest()

    message.text = "Verify"
    assert await handle_config_text(update, context)
    message.reply_text.assert_any_await(MESSAGES_EN["sheet_link_proof_missing"])
    assert user_repo.updated == []
    assert sheets_client.ensure_tabs_calls == []

    sheets_client.read_link_challenge.return_value = code
    assert await handle_config_text(update, context)
    _assert_replied_saved(message)
    assert user_repo.profile.sheet_id == VICTIM_SHEET_ID
    assert sheets_client.ensure_tabs_calls == [VICTIM_SHEET_ID]
    assert session.pending_sheet_link is None


@pytest.mark.asyncio
@pytest.mark.parametrize("expired", [False, True])
async def test_sheet_proof_rejected_in_group_or_after_expiry(expired):
    session = SessionData(
        user_id=444,
        state=ConversationState.CONFIG_AWAITING_SHEET_URL,
        pending_sheet_link=SheetLinkChallenge(
            sheet_id=VICTIM_SHEET_ID,
            code_digest=sha256(b"test-proof").hexdigest(),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=-10 if expired else 10),
        ),
    )
    user_repo = FakeUserRepo(UserProfile(telegram_user_id=444))
    sheets_client = RecordingSheetsClient()
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(FakeSessionRepo(session), user_repo, sheets_client)}
        )
    )
    update, message = _config_update(444, VICTIM_SHEET_ID)
    update.effective_chat.type = "private" if expired else "group"
    message.text = "Verify"

    assert await handle_config_text(update, context)
    error = "sheet_link_expired" if expired else "sheet_private_chat_required"
    message.reply_text.assert_awaited_once_with(MESSAGES_EN[error])
    assert user_repo.updated == []
    assert sheets_client.ensure_tabs_calls == []
    sheets_client.read_link_challenge.assert_not_awaited()


@pytest.mark.asyncio
async def test_verified_sheet_binding_survives_stale_profile_update_and_reset():
    repo = UserRepository()
    stale = UserProfile(telegram_user_id=444, language="en")
    await repo.create(stale)
    binding = stale.model_copy(update={"sheet_id": VICTIM_SHEET_ID, "sheets_validated": True})
    other = UserProfile(telegram_user_id=555, sheet_id=VICTIM_SHEET_ID)
    assert await repo.bind_sheet(binding)
    assert not await repo.bind_sheet(other)

    stale.language = "ru"
    await repo.update(stale)
    saved = await repo.get_by_telegram_id(444)
    assert saved is not None
    assert saved.language == "ru"
    assert saved.sheet_id == VICTIM_SHEET_ID
    assert saved.sheets_validated

    await repo.delete(444)
    assert not await repo.bind_sheet(other)
    assert await repo.bind_sheet(binding)


@pytest.mark.asyncio
async def test_configured_unavailable_firestore_cannot_fall_back_for_linking():
    repo = UserRepository(SimpleNamespace(is_ready=False))
    profile = UserProfile(telegram_user_id=444, sheet_id=VICTIM_SHEET_ID)
    with pytest.raises(RuntimeError, match="ownership storage is unavailable"):
        await repo.find_by_sheet_id(VICTIM_SHEET_ID)
    with pytest.raises(RuntimeError, match="ownership storage is unavailable"):
        await repo.bind_sheet(profile)


@pytest.mark.asyncio
async def test_config_fails_closed_when_ownership_check_errors():
    """SEC-1: an unavailable backend must not allow the bind through."""

    profile = UserProfile(telegram_user_id=555, language="en")
    session = SessionData(user_id=555, state=ConversationState.CONFIG_AWAITING_SHEET_URL)
    session_repo = FakeSessionRepo(session)
    user_repo = FakeUserRepo(profile)
    user_repo.find_by_sheet_id_error = RuntimeError("firestore unavailable")
    sheets_client = RecordingSheetsClient()
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(session_repo, user_repo, sheets_client)}
        )
    )
    update, message = _config_update(555, VICTIM_SHEET_ID)

    handled = await handle_config_text(update, context)

    assert handled is True
    message.reply_text.assert_any_await(MESSAGES_EN["error_occurred"])
    assert user_repo.updated == []
    assert user_repo.profile.sheet_id is None
    assert sheets_client.ensure_tabs_calls == []


@pytest.mark.asyncio
async def test_reset_cancels_all_reminder_tasks_before_deleting_user(monkeypatch):
    user_id = 123
    profile = UserProfile(
        telegram_user_id=user_id,
        language="en",
        reminder_task_name="tasks/daily",
        smart_nudges_task_name="tasks/smart",
        on_this_day_task_name="tasks/on-this-day",
    )
    session_repo = FakeSessionRepo(SessionData(user_id=user_id))
    user_repo = FakeUserRepo(profile)
    context = SimpleNamespace(
        application=SimpleNamespace(
            bot_data={"deps": FakeDeps(session_repo, user_repo)}
        )
    )
    deleted_tasks: list[str | None] = []
    monkeypatch.setattr(
        config_module,
        "delete_reminder_task",
        lambda _settings, task_name: deleted_tasks.append(task_name),
    )
    message = SimpleNamespace(reply_text=AsyncMock())
    query = SimpleNamespace(
        data="reset_confirm:yes",
        from_user=SimpleNamespace(id=user_id),
        message=message,
        answer=AsyncMock(),
    )
    update = SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id, username="user"),
        callback_query=query,
    )

    await handle_reset_confirm(update, context)

    assert deleted_tasks == ["tasks/daily", "tasks/smart", "tasks/on-this-day"]
    assert user_repo.deleted == [user_id]
    assert user_repo.profile is None
    assert session_repo._session is None
