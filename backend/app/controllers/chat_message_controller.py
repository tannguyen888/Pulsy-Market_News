"""ChatMessage API controller layer."""

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.controllers.entity_query import parse_q
from app.core.database import get_db
from app.repositories.chat_message_repository import ChatMessageRepository
from app.schemas.chat_message_schema import (
    ChatMessageCreate,
    ChatMessageResponse,
    ChatMessageUpdate,
    DeleteManyResponse,
    DeleteResponse,
    UpdateManyRequest,
    UpdateManyResponse,
)
from app.services.chat_message_service import ChatMessageService

router = APIRouter(prefix="/entities/ChatMessage", tags=["ChatMessage"])


def get_chat_message_service(db: Session = Depends(get_db)) -> ChatMessageService:
    repo = ChatMessageRepository(db)
    return ChatMessageService(repo)


@router.get("", response_model=list[ChatMessageResponse])
def list_chat_messages(
    q: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    sort_by: str | None = Query(None),
    service: ChatMessageService = Depends(get_chat_message_service),
):
    return service.list(parse_q(q), limit, skip, sort_by)


@router.post("", response_model=ChatMessageResponse, status_code=status.HTTP_201_CREATED)
def create_chat_message(
    item: ChatMessageCreate,
    service: ChatMessageService = Depends(get_chat_message_service),
):
    return service.create(item)


@router.delete("", response_model=DeleteManyResponse)
def delete_many_chat_messages(
    filters: dict = Body(default_factory=dict),
    service: ChatMessageService = Depends(get_chat_message_service),
):
    return DeleteManyResponse(deleted=service.delete_many(filters))


@router.post("/bulk", response_model=list[ChatMessageResponse], status_code=status.HTTP_201_CREATED)
def bulk_create_chat_messages(
    items: list[ChatMessageCreate],
    service: ChatMessageService = Depends(get_chat_message_service),
):
    return service.bulk_create(items)


@router.put("/bulk", response_model=list[ChatMessageResponse])
def bulk_update_chat_messages(
    items: list[dict],
    service: ChatMessageService = Depends(get_chat_message_service),
):
    return service.bulk_update(items)


@router.patch("/update-many", response_model=UpdateManyResponse)
def update_many_chat_messages(
    req: UpdateManyRequest,
    service: ChatMessageService = Depends(get_chat_message_service),
):
    return UpdateManyResponse(updated=service.update_many(req.q, req.data))


@router.get("/{chat_message_id}", response_model=ChatMessageResponse)
def get_chat_message(
    chat_message_id: str,
    service: ChatMessageService = Depends(get_chat_message_service),
):
    if not (item := service.get_by_id(chat_message_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ChatMessage not found")
    return item


@router.put("/{chat_message_id}", response_model=ChatMessageResponse)
def update_chat_message(
    chat_message_id: str,
    item: ChatMessageUpdate,
    service: ChatMessageService = Depends(get_chat_message_service),
):
    if not (updated := service.update(chat_message_id, item)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ChatMessage not found")
    return updated


@router.delete("/{chat_message_id}", response_model=DeleteResponse)
def delete_chat_message(
    chat_message_id: str,
    service: ChatMessageService = Depends(get_chat_message_service),
):
    if not service.delete(chat_message_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ChatMessage not found")
    return DeleteResponse(message="ChatMessage deleted successfully")


@router.put("/{chat_message_id}/restore", response_model=ChatMessageResponse)
def restore_chat_message(
    chat_message_id: str,
    service: ChatMessageService = Depends(get_chat_message_service),
):
    if not (restored := service.restore(chat_message_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ChatMessage not found")
    return restored
