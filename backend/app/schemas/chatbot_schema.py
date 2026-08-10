"""Chatbot request/response schemas."""

from pydantic import BaseModel, Field


class ChatbotMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


class ChatbotMessageResponse(BaseModel):
    intent: str
    confidence: float
    response: str
