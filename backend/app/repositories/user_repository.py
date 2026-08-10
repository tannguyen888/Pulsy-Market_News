"""User data access layer."""

from sqlalchemy.orm import Session

from app.models.user_model import User
from app.repositories.query_helpers import apply_filters, apply_sort


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: dict) -> User:
        item = User(**payload)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def list(self, filters: dict | None, limit: int, skip: int, sort_by: str | None) -> list[User]:
        query = self.db.query(User).filter(User.is_deleted.is_(False))
        query = apply_filters(query, User, filters)
        query = apply_sort(query, User, sort_by)
        return query.offset(skip).limit(limit).all()

    def get_by_id(self, item_id: str) -> User | None:
        return self.db.query(User).filter(User.id == item_id, User.is_deleted.is_(False)).first()

    def get_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(User.email == email, User.is_deleted.is_(False)).first()

    def update(self, item: User, payload: dict) -> User:
        for field, value in payload.items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def soft_delete(self, item: User) -> None:
        item.is_deleted = True
        self.db.commit()
