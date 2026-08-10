"""NewsArticle schema definitions."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class CategoryEnum(str, Enum):
    stocks = "stocks"
    crypto = "crypto"
    gold = "gold"
    forex = "forex"


class PriorityEnum(str, Enum):
    breaking = "breaking"
    high = "high"
    normal = "normal"


class SentimentEnum(str, Enum):
    bullish = "bullish"
    bearish = "bearish"
    neutral = "neutral"


class NewsArticleBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    summary: str = Field(..., min_length=1)
    category: CategoryEnum
    source: str = Field(..., min_length=1, max_length=255)
    source_url: str | None = None
    image_url: str | None = None
    priority: PriorityEnum | None = None
    sentiment: SentimentEnum | None = None
    tags: list[str] = Field(default_factory=list)


class NewsArticleCreate(NewsArticleBase):
    created_by_id: str | None = None


class NewsArticleUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    summary: str | None = Field(None, min_length=1)
    category: CategoryEnum | None = None
    source: str | None = Field(None, min_length=1, max_length=255)
    source_url: str | None = None
    image_url: str | None = None
    priority: PriorityEnum | None = None
    sentiment: SentimentEnum | None = None
    tags: list[str] | None = None
    created_by_id: str | None = None


class NewsArticleResponse(NewsArticleBase):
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
    data: NewsArticleUpdate


class UpdateManyResponse(BaseModel):
    updated: int


