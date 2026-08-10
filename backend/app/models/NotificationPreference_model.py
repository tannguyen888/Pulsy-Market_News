"""NotificationPreference model definitions."""

import uuid

from sqlalchemy import Boolean, Column, DateTime, String, func

from app.core.database import Base


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    stocks_enabled = Column(Boolean, nullable=False, default=True)
    crypto_enabled = Column(Boolean, nullable=False, default=True)
    gold_enabled = Column(Boolean, nullable=False, default=True)
    forex_enabled = Column(Boolean, nullable=False, default=True)
    breaking_only = Column(Boolean, nullable=False, default=False)
    quiet_hours_start = Column(String(5), nullable=True)
    quiet_hours_end = Column(String(5), nullable=True)
    created_by_id = Column(String(64), nullable=True)
    created_date = Column(DateTime, nullable=False, server_default=func.now())
    updated_date = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, nullable=False, default=False)