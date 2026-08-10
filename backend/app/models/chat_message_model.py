"""ChatMessage model definitions."""

import uuid

from sqlalchemy import Boolean, Column, DateTime, String, Text, func

from app.core.database import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    kind = Column(String(30), nullable=True)
    article_id = Column(String(36), nullable=True)
    created_by_id = Column(String(64), nullable=True)
    created_date = Column(DateTime, nullable=False, server_default=func.now())
    updated_date = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, nullable=False, default=False)
