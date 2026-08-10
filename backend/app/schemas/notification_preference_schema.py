"""NotificationPreference schema definitions."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationPreferenceBase(BaseModel):
    stocks_enabled: bool = True
    crypto_enabled: bool = True
    gold_enabled: bool = True
    forex_enabled: bool = True
    breaking_only: bool = False
    quiet_hours_start: str | None = Field(None, pattern=r"^([01]\\d|2[0-3]):[0-5]\\d$")
    quiet_hours_end: str | None = Field(None, pattern=r"^([01]\\d|2[0-3]):[0-5]\\d$")


class NotificationPreferenceCreate(NotificationPreferenceBase):
    created_by_id: str | None = None


class NotificationPreferenceUpdate(BaseModel):
    stocks_enabled: bool | None = None
    crypto_enabled: bool | None = None
    gold_enabled: bool | None = None
    forex_enabled: bool | None = None
    breaking_only: bool | None = None
    quiet_hours_start: str | None = Field(None, pattern=r"^([01]\\d|2[0-3]):[0-5]\\d$")
    quiet_hours_end: str | None = Field(None, pattern=r"^([01]\\d|2[0-3]):[0-5]\\d$")
    created_by_id: str | None = None


class NotificationPreferenceResponse(NotificationPreferenceBase):
    id: str
    created_date: datetime
    updated_date: datetime
    created_by_id: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    message: str


class DeleteManyResponse(BaseModel):
    deleted: int


class UpdateManyRequest(BaseModel):
    q: dict = Field(default_factory=dict)
    data: NotificationPreferenceUpdate


class UpdateManyResponse(BaseModel):
    updated: int
