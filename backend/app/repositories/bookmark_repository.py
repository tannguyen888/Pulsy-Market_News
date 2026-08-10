"""Bookmark data access layer."""

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.bookmark_model import Bookmark
from app.repositories.query_helpers import apply_filters, apply_sort


class BookmarkRepository:
    def __init__(self, db: Session):
        self.db = db
        self._uses_integer_id: bool | None = None

    def _is_integer_id_schema(self) -> bool:
        if self._uses_integer_id is not None:
            return self._uses_integer_id

        try:
            columns = self.db.execute(text("PRAGMA table_info(bookmarks)")).fetchall()
            for column in columns:
                name = str(column[1]).lower()
                if name != "id":
                    continue
                declared_type = str(column[2] or "").upper()
                self._uses_integer_id = "INT" in declared_type
                break
            else:
                self._uses_integer_id = False
        except Exception:
            self._uses_integer_id = False

        return self._uses_integer_id

    def create(self, payload: dict) -> Bookmark:
        article_id = payload.get("article_id")

        if self._is_integer_id_schema():
            insert_payload = dict(payload)
            insert_payload.pop("id", None)
            try:
                self.db.execute(
                    text(
                        "INSERT INTO bookmarks (article_id, created_by_id, is_deleted, created_date, updated_date) "
                        "VALUES (:article_id, :created_by_id, :is_deleted, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
                    ),
                    {
                        "article_id": insert_payload.get("article_id"),
                        "created_by_id": insert_payload.get("created_by_id"),
                        "is_deleted": bool(insert_payload.get("is_deleted", False)),
                    },
                )
            except IntegrityError:
                self.db.rollback()
                existing = (
                    self.db.query(Bookmark)
                    .filter(Bookmark.article_id == article_id, Bookmark.is_deleted.is_(False))
                    .first()
                )
                if existing is not None:
                    return existing
                raise

            inserted_row_id = self.db.execute(text("SELECT last_insert_rowid()")).scalar_one()
            self.db.commit()

            item = self.db.query(Bookmark).filter(Bookmark.id == inserted_row_id).first()
            if item is None:
                item = self.db.query(Bookmark).order_by(Bookmark.created_date.desc()).first()
            if item is None:
                raise RuntimeError("Failed to create bookmark")
            return item

        item = Bookmark(**payload)
        self.db.add(item)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            existing = (
                self.db.query(Bookmark)
                .filter(Bookmark.article_id == article_id, Bookmark.is_deleted.is_(False))
                .first()
            )
            if existing is not None:
                return existing
            raise
        self.db.refresh(item)
        return item

    def bulk_create(self, payloads: list[dict]) -> list[Bookmark]:
        if self._is_integer_id_schema():
            return [self.create(payload) for payload in payloads]

        items = [Bookmark(**payload) for payload in payloads]
        self.db.add_all(items)
        self.db.commit()
        for item in items:
            self.db.refresh(item)
        return items

    def list(self, filters: dict | None, limit: int, skip: int, sort_by: str | None) -> list[Bookmark]:
        query = self.db.query(Bookmark).filter(Bookmark.is_deleted.is_(False))
        query = apply_filters(query, Bookmark, filters)
        query = apply_sort(query, Bookmark, sort_by)
        return query.offset(skip).limit(limit).all()

    def get_by_id(self, item_id: str, include_deleted: bool = False) -> Bookmark | None:
        query = self.db.query(Bookmark).filter(Bookmark.id == item_id)
        if not include_deleted:
            query = query.filter(Bookmark.is_deleted.is_(False))
        return query.first()

    def update(self, item: Bookmark, payload: dict) -> Bookmark:
        for field, value in payload.items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def soft_delete(self, item: Bookmark) -> None:
        item.is_deleted = True
        self.db.commit()

    def soft_delete_many(self, filters: dict) -> int:
        query = self.db.query(Bookmark).filter(Bookmark.is_deleted.is_(False))
        query = apply_filters(query, Bookmark, filters)
        items = query.all()
        for item in items:
            item.is_deleted = True
        self.db.commit()
        return len(items)

    def update_many(self, filters: dict, payload: dict) -> int:
        query = self.db.query(Bookmark).filter(Bookmark.is_deleted.is_(False))
        query = apply_filters(query, Bookmark, filters)
        items = query.all()
        for item in items:
            for field, value in payload.items():
                setattr(item, field, value)
        self.db.commit()
        return len(items)

    def restore(self, item: Bookmark) -> Bookmark:
        item.is_deleted = False
        self.db.commit()
        self.db.refresh(item)
        return item