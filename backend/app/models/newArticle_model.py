"""NewsArticle model definitions."""

import uuid

from sqlalchemy import Boolean, Column, DateTime, String, Text, func

from app.core.database import Base


class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    category = Column(String(20), nullable=False)
    source = Column(String(255), nullable=False)
    source_url = Column(String(500), nullable=True)
    image_url = Column(String(500), nullable=True)
    priority = Column(String(20), nullable=True)
    sentiment = Column(String(20), nullable=True)
    tags = Column(Text, nullable=True)
    created_by_id = Column(String(64), nullable=True)
    created_date = Column(DateTime, nullable=False, server_default=func.now())
    updated_date = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, nullable=False, default=False)