"""Bookmark model definitions."""

import uuid

from sqlalchemy import Boolean, Column, DateTime, String, func

from app.core.database import Base


class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    article_id = Column(String(36), nullable=False, index=True)
    created_by_id = Column(String(64), nullable=True)
    created_date = Column(DateTime, nullable=False, server_default=func.now())
    updated_date = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, nullable=False, default=False)