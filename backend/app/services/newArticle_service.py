"""NewsArticle business logic layer."""

from __future__ import annotations

import json

from app.models.newArticle_model import NewsArticle
from app.repositories.newArticle_repository import NewArticleRepository
from app.schemas.newArticle_schema import NewsArticleCreate, NewsArticleUpdate


class NewArticleService:
    def __init__(self, repo: NewArticleRepository):
        self.repo = repo

    def create(self, payload: NewsArticleCreate) -> NewsArticle:
        item = self.repo.create(payload.model_dump())
        item.tags = json.loads(item.tags) if item.tags else []
        return item

    def bulk_create(self, payloads: list[NewsArticleCreate]) -> list[NewsArticle]:
        items = self.repo.bulk_create([payload.model_dump() for payload in payloads])
        for item in items:
            item.tags = json.loads(item.tags) if item.tags else []
        return items

    def list(self, filters: dict | None, limit: int, skip: int, sort_by: str | None) -> list[NewsArticle]:
        items = self.repo.list(filters, limit, skip, sort_by)
        for item in items:
            item.tags = json.loads(item.tags) if item.tags else []
        return items

    def get_by_id(self, item_id: str, include_deleted: bool = False) -> NewsArticle | None:
        item = self.repo.get_by_id(item_id, include_deleted=include_deleted)
        if item:
            item.tags = json.loads(item.tags) if item.tags else []
        return item

    def update(self, item_id: str, payload: NewsArticleUpdate) -> NewsArticle | None:
        item = self.repo.get_by_id(item_id)
        if not item:
            return None
        updated = self.repo.update(item, payload.model_dump(exclude_unset=True))
        updated.tags = json.loads(updated.tags) if updated.tags else []
        return updated

    def delete(self, item_id: str) -> bool:
        item = self.repo.get_by_id(item_id)
        if not item:
            return False
        self.repo.soft_delete(item)
        return True

    def delete_many(self, filters: dict) -> int:
        return self.repo.soft_delete_many(filters)

    def update_many(self, filters: dict, payload: NewsArticleUpdate) -> int:
        return self.repo.update_many(filters, payload.model_dump(exclude_unset=True))

    def bulk_update(self, payloads: list[dict]) -> list[NewsArticle]:
        updated_items = []
        for payload in payloads:
            item_id = payload.get("id")
            if not item_id:
                continue
            item = self.repo.get_by_id(item_id)
            if not item:
                continue
            update_payload = {k: v for k, v in payload.items() if k != "id"}
            updated_item = self.repo.update(item, update_payload)
            updated_item.tags = json.loads(updated_item.tags) if updated_item.tags else []
            updated_items.append(updated_item)
        return updated_items

    def restore(self, item_id: str) -> NewsArticle | None:
        item = self.repo.get_by_id(item_id, include_deleted=True)
        if not item:
            return None
        restored = self.repo.restore(item)
        restored.tags = json.loads(restored.tags) if restored.tags else []
        return restored