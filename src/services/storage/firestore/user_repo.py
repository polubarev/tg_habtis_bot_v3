import asyncio
from hashlib import sha256
from typing import Any, Dict, Optional

try:
    from google.cloud import firestore as firestore_module
    from google.cloud.firestore_v1.base_query import FieldFilter as FieldFilterType
except Exception:  # pragma: no cover - optional dependency
    firestore_module: Any = None  # type: ignore[no-redef]
    FieldFilterType: Any = None  # type: ignore[no-redef]

from src.models.user import UserProfile
from src.config.settings import get_settings
from src.core.logging import get_logger
from src.services.storage.firestore.client import FirestoreClient
from src.services.storage.interfaces import IUserRepository

logger = get_logger(__name__)
_SHEET_FIELDS = {"sheet_id", "sheet_url", "sheets_validated"}


class UserRepository(IUserRepository):
    """Persist profiles and verified sheet bindings."""

    def __init__(self, client: FirestoreClient | None = None):
        self.client = client
        self._binding_client = client
        settings = get_settings()
        self.collection_name = settings.firestore_collection_users
        self._store: Dict[int, UserProfile] = {}
        self._memory_claims: dict[str, int] = {}

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[UserProfile]:
        if self.client and self.client.is_ready:
            try:
                doc_ref = self.client.collection(self.collection_name).document(str(telegram_id))
                doc = doc_ref.get()
                if doc.exists:
                    profile = UserProfile(**doc.to_dict())
                    self._store[telegram_id] = profile.model_copy(deep=True)
                    return profile
            except Exception as exc:
                logger.warning("Firestore unavailable for users; falling back to memory", error=str(exc))
                self.client = None
        cached = self._store.get(telegram_id)
        return cached.model_copy(deep=True) if cached else None

    async def find_by_sheet_id(self, sheet_id: str) -> Optional[UserProfile]:
        """Return the profile that already owns this sheet, if any.

        Used to stop one user binding another user's diary sheet (SEC-1).
        Raises on backend failure so callers can fail closed rather than
        silently allowing the bind.
        """

        if not sheet_id:
            return None
        if self._binding_client is not None:
            return await asyncio.to_thread(self._find_by_sheet_id_sync, sheet_id)
        for profile in self._store.values():
            if profile.sheet_id == sheet_id:
                return profile
        return None

    def _sheet_profiles(self, client: FirestoreClient, sheet_id: str):
        collection = client.collection(self.collection_name)
        if FieldFilterType is not None:
            return collection.where(filter=FieldFilterType("sheet_id", "==", sheet_id))
        return collection.where("sheet_id", "==", sheet_id)  # pragma: no cover

    def _find_by_sheet_id_sync(self, sheet_id: str) -> UserProfile | None:
        client = self._binding_client
        if client is None or not client.is_ready:
            raise RuntimeError("Sheet ownership storage is unavailable")
        matches = self._sheet_profiles(client, sheet_id).limit(2).get()
        if len(matches) > 1:
            raise RuntimeError("Conflicting legacy sheet bindings")
        return UserProfile(**matches[0].to_dict()) if matches else None

    async def bind_sheet(self, user: UserProfile) -> bool:
        sheet_id = user.sheet_id
        if not sheet_id:
            raise ValueError("Sheet ID is required")
        if self._binding_client is not None:
            return await asyncio.to_thread(self._bind_sheet_sync, user, sheet_id)

        owner = self._memory_claims.get(sheet_id)
        if owner is not None and owner != user.telegram_user_id:
            return False
        if any(
            profile.sheet_id == sheet_id and profile.telegram_user_id != user.telegram_user_id
            for profile in self._store.values()
        ):
            return False
        current = self._store.get(user.telegram_user_id, user)
        self._store[user.telegram_user_id] = current.model_copy(
            update=user.model_dump(include=_SHEET_FIELDS), deep=True
        )
        self._memory_claims[sheet_id] = user.telegram_user_id
        return True

    def _bind_sheet_sync(self, user: UserProfile, sheet_id: str) -> bool:
        client = self._binding_client
        if client is None or not client.is_ready or firestore_module is None:
            raise RuntimeError("Sheet ownership storage is unavailable")
        user_id = user.telegram_user_id
        user_ref = client.collection(self.collection_name).document(str(user_id))
        claim_id = sha256(sheet_id.encode()).hexdigest()
        claim_ref = client.collection(f"{self.collection_name}_sheet_claims").document(claim_id)

        @firestore_module.transactional
        def commit(transaction):
            claim = claim_ref.get(transaction=transaction)
            if claim.exists and claim.get("telegram_user_id") != user_id:
                return None
            for profile in self._sheet_profiles(client, sheet_id).limit(2).get(
                transaction=transaction
            ):
                if profile.get("telegram_user_id") != user_id:
                    return None
            current = user_ref.get(transaction=transaction)
            data = user.model_dump(include=_SHEET_FIELDS, mode="json")
            if current.exists:
                profile = UserProfile(**current.to_dict()).model_copy(update=data)
                transaction.update(user_ref, data)
            else:
                profile = user
                transaction.set(user_ref, user.model_dump(mode="json"))
            transaction.set(claim_ref, {"telegram_user_id": user_id})
            return profile

        profile = commit(client.raw_client.transaction())
        if profile is None:
            return False
        self._store[user_id] = profile.model_copy(deep=True)
        return True

    async def list_all(self) -> list[UserProfile]:
        if self.client and self.client.is_ready:
            try:
                profiles: list[UserProfile] = []
                for doc in self.client.collection(self.collection_name).stream():
                    profiles.append(UserProfile(**doc.to_dict()))
                return profiles
            except Exception as exc:
                logger.warning("Firestore unavailable for users; falling back to memory", error=str(exc))
                self.client = None
        return list(self._store.values())

    async def create(self, user: UserProfile) -> UserProfile:
        return await self.update(user)

    async def update(self, user: UserProfile) -> UserProfile:
        user_id = user.telegram_user_id
        data = user.model_dump(mode="json", exclude=_SHEET_FIELDS)
        if self.client and self.client.is_ready:
            try:
                self.client.collection(self.collection_name).document(str(user_id)).set(
                    data, merge=True
                )
            except Exception as exc:
                logger.warning("Firestore unavailable for users; falling back to memory", error=str(exc))
                self.client = None
        cached = self._store.get(user_id, UserProfile(telegram_user_id=user_id))
        profile = user.model_copy(update=cached.model_dump(include=_SHEET_FIELDS), deep=True)
        self._store[user_id] = profile
        return profile.model_copy(deep=True)

    async def delete(self, telegram_id: int) -> bool:
        if self.client and self.client.is_ready:
            try:
                self.client.collection(self.collection_name).document(str(telegram_id)).delete()
            except Exception as exc:
                logger.warning("Firestore unavailable for users; falling back to memory", error=str(exc))
                self.client = None
        return self._store.pop(telegram_id, None) is not None
