"""NotificationPreference data access layer."""

from sqlalchemy.orm import Session

from app.models.NotificationPreference_model import NotificationPreference
from app.repositories.query_helpers import apply_filters, apply_sort


class NotificationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: dict) -> NotificationPreference:
        item = NotificationPreference(**payload)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def bulk_create(self, payloads: list[dict]) -> list[NotificationPreference]:
        items = [NotificationPreference(**payload) for payload in payloads]
        self.db.add_all(items)
        self.db.commit()
        for item in items:
            self.db.refresh(item)
        return items

    def list(
        self,
        filters: dict | None,
        limit: int,
        skip: int,
        sort_by: str | None,
    ) -> list[NotificationPreference]:
        query = self.db.query(NotificationPreference).filter(NotificationPreference.is_deleted.is_(False))
        query = apply_filters(query, NotificationPreference, filters)
        query = apply_sort(query, NotificationPreference, sort_by)
        return query.offset(skip).limit(limit).all()

    def get_by_id(self, item_id: str, include_deleted: bool = False) -> NotificationPreference | None:
        query = self.db.query(NotificationPreference).filter(NotificationPreference.id == item_id)
        if not include_deleted:
            query = query.filter(NotificationPreference.is_deleted.is_(False))
        return query.first()

    def update(self, item: NotificationPreference, payload: dict) -> NotificationPreference:
        for field, value in payload.items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def soft_delete(self, item: NotificationPreference) -> None:
        item.is_deleted = True
        self.db.commit()

    def soft_delete_many(self, filters: dict) -> int:
        query = self.db.query(NotificationPreference).filter(NotificationPreference.is_deleted.is_(False))
        query = apply_filters(query, NotificationPreference, filters)
        items = query.all()
        for item in items:
            item.is_deleted = True
        self.db.commit()
        return len(items)

    def update_many(self, filters: dict, payload: dict) -> int:
        query = self.db.query(NotificationPreference).filter(NotificationPreference.is_deleted.is_(False))
        query = apply_filters(query, NotificationPreference, filters)
        items = query.all()
        for item in items:
            for field, value in payload.items():
                setattr(item, field, value)
        self.db.commit()
        return len(items)

    def restore(self, item: NotificationPreference) -> NotificationPreference:
        item.is_deleted = False
        self.db.commit()
        self.db.refresh(item)
        return item