"""Bookmark schema definitions."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BookmarkBase(BaseModel):
    article_id: str = Field(..., min_length=1, max_length=36)


class BookmarkCreate(BookmarkBase):
    created_by_id: str | None = None


class BookmarkUpdate(BaseModel):
    article_id: str | None = Field(None, min_length=1, max_length=36)
    created_by_id: str | None = None


class BookmarkResponse(BookmarkBase):
    id: str | int
    created_date: datetime
    updated_date: datetime
    created_by_id: str | int | None = None

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    message: str


class DeleteManyResponse(BaseModel):
    deleted: int


class UpdateManyRequest(BaseModel):
    q: dict = Field(default_factory=dict)
    data: BookmarkUpdate


class UpdateManyResponse(BaseModel):
    updated: int