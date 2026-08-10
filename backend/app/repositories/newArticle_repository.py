"""NewsArticle data access layer."""

import json

from sqlalchemy.orm import Session

from app.models.newArticle_model import NewsArticle
from app.repositories.query_helpers import apply_filters, apply_sort


class NewArticleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: dict) -> NewsArticle:
        payload["tags"] = json.dumps(payload.get("tags", []))
        item = NewsArticle(**payload)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def bulk_create(self, payloads: list[dict]) -> list[NewsArticle]:
        items = []
        for payload in payloads:
            payload["tags"] = json.dumps(payload.get("tags", []))
            items.append(NewsArticle(**payload))
        self.db.add_all(items)
        self.db.commit()
        for item in items:
            self.db.refresh(item)
        return items

    def list(self, filters: dict | None, limit: int, skip: int, sort_by: str | None) -> list[NewsArticle]:
        query = self.db.query(NewsArticle).filter(NewsArticle.is_deleted.is_(False))
        query = apply_filters(query, NewsArticle, filters)
        query = apply_sort(query, NewsArticle, sort_by)
        return query.offset(skip).limit(limit).all()

    def get_by_id(self, item_id: str, include_deleted: bool = False) -> NewsArticle | None:
        query = self.db.query(NewsArticle).filter(NewsArticle.id == item_id)
        if not include_deleted:
            query = query.filter(NewsArticle.is_deleted.is_(False))
        return query.first()

    def update(self, item: NewsArticle, payload: dict) -> NewsArticle:
        if "tags" in payload:
            payload["tags"] = json.dumps(payload["tags"])
        for field, value in payload.items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def soft_delete(self, item: NewsArticle) -> None:
        item.is_deleted = True
        self.db.commit()

    def soft_delete_many(self, filters: dict) -> int:
        query = self.db.query(NewsArticle).filter(NewsArticle.is_deleted.is_(False))
        query = apply_filters(query, NewsArticle, filters)
        items = query.all()
        for item in items:
            item.is_deleted = True
        self.db.commit()
        return len(items)

    def update_many(self, filters: dict, payload: dict) -> int:
        if "tags" in payload:
            payload["tags"] = json.dumps(payload["tags"])
        query = self.db.query(NewsArticle).filter(NewsArticle.is_deleted.is_(False))
        query = apply_filters(query, NewsArticle, filters)
        items = query.all()
        for item in items:
            for field, value in payload.items():
                setattr(item, field, value)
        self.db.commit()
        return len(items)

    def restore(self, item: NewsArticle) -> NewsArticle:
        item.is_deleted = False
        self.db.commit()
        self.db.refresh(item)
        return item

    