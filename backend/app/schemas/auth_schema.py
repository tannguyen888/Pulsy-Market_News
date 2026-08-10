"""Authentication schema definitions."""

from pydantic import BaseModel, Field, model_validator


class TokenRequest(BaseModel):
    email: str | None = Field(default=None, min_length=3, max_length=255)
    user_id: str | None = Field(default=None, min_length=1, max_length=36)

    @model_validator(mode="after")
    def validate_identity(self) -> "TokenRequest":
        if not self.email and not self.user_id:
            raise ValueError("Either email or user_id is required")
        return self


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class OAuthLoginRequest(BaseModel):
    id_token: str = Field(..., min_length=20)


class TokenPayloadResponse(BaseModel):
    sub: str
    email: str
    role: str
    exp: int
    iat: int
