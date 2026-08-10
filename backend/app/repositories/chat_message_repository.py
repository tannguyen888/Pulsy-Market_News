"""ChatMessage data access layer."""

from sqlalchemy.orm import Session

from app.models.chat_message_model import ChatMessage
from app.repositories.query_helpers import apply_filters, apply_sort


class ChatMessageRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: dict) -> ChatMessage:
        item = ChatMessage(**payload)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def bulk_create(self, payloads: list[dict]) -> list[ChatMessage]:
        items = [ChatMessage(**payload) for payload in payloads]
        self.db.add_all(items)
        self.db.commit()
        for item in items:
            self.db.refresh(item)
        return items

    def list(self, filters: dict | None, limit: int, skip: int, sort_by: str | None) -> list[ChatMessage]:
        query = self.db.query(ChatMessage).filter(ChatMessage.is_deleted.is_(False))
        query = apply_filters(query, ChatMessage, filters)
        query = apply_sort(query, ChatMessage, sort_by)
        return query.offset(skip).limit(limit).all()

    def get_by_id(self, item_id: str, include_deleted: bool = False) -> ChatMessage | None:
        query = self.db.query(ChatMessage).filter(ChatMessage.id == item_id)
        if not include_deleted:
            query = query.filter(ChatMessage.is_deleted.is_(False))
        return query.first()

    def update(self, item: ChatMessage, payload: dict) -> ChatMessage:
        for field, value in payload.items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def soft_delete(self, item: ChatMessage) -> None:
        item.is_deleted = True
        self.db.commit()

    def soft_delete_many(self, filters: dict) -> int:
        query = self.db.query(ChatMessage).filter(ChatMessage.is_deleted.is_(False))
        query = apply_filters(query, ChatMessage, filters)
        items = query.all()
        for item in items:
            item.is_deleted = True
        self.db.commit()
        return len(items)

    def update_many(self, filters: dict, payload: dict) -> int:
        query = self.db.query(ChatMessage).filter(ChatMessage.is_deleted.is_(False))
        query = apply_filters(query, ChatMessage, filters)
        items = query.all()
        for item in items:
            for field, value in payload.items():
                setattr(item, field, value)
        self.db.commit()
        return len(items)

    def restore(self, item: ChatMessage) -> ChatMessage:
        item.is_deleted = False
        self.db.commit()
        self.db.refresh(item)
        return item
