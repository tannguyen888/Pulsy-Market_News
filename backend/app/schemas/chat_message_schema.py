"""ChatMessage schema definitions."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class RoleEnum(str, Enum):
    user = "user"
    assistant = "assistant"


class KindEnum(str, Enum):
    chat = "chat"
    recommendation = "recommendation"
    daily_idea = "daily_idea"


class ChatMessageBase(BaseModel):
    role: RoleEnum
    content: str = Field(..., min_length=1)
    kind: KindEnum | None = None
    article_id: str | None = None


class ChatMessageCreate(ChatMessageBase):
    created_by_id: str | None = None


class ChatMessageUpdate(BaseModel):
    role: RoleEnum | None = None
    content: str | None = Field(None, min_length=1)
    kind: KindEnum | None = None
    article_id: str | None = None
    created_by_id: str | None = None


class ChatMessageResponse(ChatMessageBase):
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
    data: ChatMessageUpdate


class UpdateManyResponse(BaseModel):
    updated: int
