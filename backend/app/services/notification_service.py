"""NotificationPreference business logic layer."""

from __future__ import annotations

from app.models.NotificationPreference_model import NotificationPreference
from app.repositories.Notification_repository import NotificationRepository
from app.schemas.notification_preference_schema import (
    NotificationPreferenceCreate,
    NotificationPreferenceUpdate,
)


class NotificationService:
    def __init__(self, repo: NotificationRepository):
        self.repo = repo

    def create(self, payload: NotificationPreferenceCreate) -> NotificationPreference:
        return self.repo.create(payload.model_dump())

    def bulk_create(self, payloads: list[NotificationPreferenceCreate]) -> list[NotificationPreference]:
        return self.repo.bulk_create([payload.model_dump() for payload in payloads])

    def list(
        self,
        filters: dict | None,
        limit: int,
        skip: int,
        sort_by: str | None,
    ) -> list[NotificationPreference]:
        return self.repo.list(filters, limit, skip, sort_by)

    def get_by_id(self, item_id: str, include_deleted: bool = False) -> NotificationPreference | None:
        return self.repo.get_by_id(item_id, include_deleted=include_deleted)

    def update(self, item_id: str, payload: NotificationPreferenceUpdate) -> NotificationPreference | None:
        item = self.repo.get_by_id(item_id)
        if not item:
            return None
        return self.repo.update(item, payload.model_dump(exclude_unset=True))

    def delete(self, item_id: str) -> bool:
        item = self.repo.get_by_id(item_id)
        if not item:
            return False
        self.repo.soft_delete(item)
        return True

    def delete_many(self, filters: dict) -> int:
        return self.repo.soft_delete_many(filters)

    def update_many(self, filters: dict, payload: NotificationPreferenceUpdate) -> int:
        return self.repo.update_many(filters, payload.model_dump(exclude_unset=True))

    def bulk_update(self, payloads: list[dict]) -> list[NotificationPreference]:
        updated_items = []
        for payload in payloads:
            item_id = payload.get("id")
            if not item_id:
                continue
            item = self.repo.get_by_id(item_id)
            if not item:
                continue
            update_payload = {k: v for k, v in payload.items() if k != "id"}
            updated_items.append(self.repo.update(item, update_payload))
        return updated_items

    def restore(self, item_id: str) -> NotificationPreference | None:
        item = self.repo.get_by_id(item_id, include_deleted=True)
        if not item:
            return None
        return self.repo.restore(item)
