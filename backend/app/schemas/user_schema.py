"""User schema definitions."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class UserRoleEnum(str, Enum):
    admin = "admin"
    user = "user"


class UserBase(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    full_name: str = Field(..., min_length=1, max_length=255)
    role: UserRoleEnum


class UserCreate(UserBase):
    created_by_id: str | None = None


class UserUpdate(BaseModel):
    email: str | None = Field(None, min_length=3, max_length=255)
    full_name: str | None = Field(None, min_length=1, max_length=255)
    role: UserRoleEnum | None = None


class UserResponse(UserBase):
    id: str
    created_date: datetime
    updated_date: datetime
    created_by_id: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    message: str
