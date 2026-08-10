"""NotificationPreference API controller layer."""

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.controllers.entity_query import parse_q
from app.core.database import get_db
from app.repositories.Notification_repository import NotificationRepository
from app.schemas.notification_preference_schema import (
    DeleteManyResponse,
    DeleteResponse,
    NotificationPreferenceCreate,
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate,
    UpdateManyRequest,
    UpdateManyResponse,
)
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/entities/NotificationPreference", tags=["NotificationPreference"])


def get_notification_service(db: Session = Depends(get_db)) -> NotificationService:
    repo = NotificationRepository(db)
    return NotificationService(repo)


@router.get("", response_model=list[NotificationPreferenceResponse])
def list_notification_preferences(
    q: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    sort_by: str | None = Query(None),
    service: NotificationService = Depends(get_notification_service),
):
    return service.list(parse_q(q), limit, skip, sort_by)


@router.post("", response_model=NotificationPreferenceResponse, status_code=status.HTTP_201_CREATED)
def create_notification_preference(
    item: NotificationPreferenceCreate,
    service: NotificationService = Depends(get_notification_service),
):
    return service.create(item)


@router.delete("", response_model=DeleteManyResponse)
def delete_many_notification_preferences(
    filters: dict = Body(default_factory=dict),
    service: NotificationService = Depends(get_notification_service),
):
    return DeleteManyResponse(deleted=service.delete_many(filters))


@router.post("/bulk", response_model=list[NotificationPreferenceResponse], status_code=status.HTTP_201_CREATED)
def bulk_create_notification_preferences(
    items: list[NotificationPreferenceCreate],
    service: NotificationService = Depends(get_notification_service),
):
    return service.bulk_create(items)


@router.put("/bulk", response_model=list[NotificationPreferenceResponse])
def bulk_update_notification_preferences(
    items: list[dict],
    service: NotificationService = Depends(get_notification_service),
):
    return service.bulk_update(items)


@router.patch("/update-many", response_model=UpdateManyResponse)
def update_many_notification_preferences(
    req: UpdateManyRequest,
    service: NotificationService = Depends(get_notification_service),
):
    return UpdateManyResponse(updated=service.update_many(req.q, req.data))


@router.get("/{notification_preference_id}", response_model=NotificationPreferenceResponse)
def get_notification_preference(
    notification_preference_id: str,
    service: NotificationService = Depends(get_notification_service),
):
    if not (item := service.get_by_id(notification_preference_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NotificationPreference not found")
    return item


@router.put("/{notification_preference_id}", response_model=NotificationPreferenceResponse)
def update_notification_preference(
    notification_preference_id: str,
    item: NotificationPreferenceUpdate,
    service: NotificationService = Depends(get_notification_service),
):
    if not (updated := service.update(notification_preference_id, item)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NotificationPreference not found")
    return updated


@router.delete("/{notification_preference_id}", response_model=DeleteResponse)
def delete_notification_preference(
    notification_preference_id: str,
    service: NotificationService = Depends(get_notification_service),
):
    if not service.delete(notification_preference_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NotificationPreference not found")
    return DeleteResponse(message="NotificationPreference deleted successfully")


@router.put("/{notification_preference_id}/restore", response_model=NotificationPreferenceResponse)
def restore_notification_preference(
    notification_preference_id: str,
    service: NotificationService = Depends(get_notification_service),
):
    if not (restored := service.restore(notification_preference_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NotificationPreference not found")
    return restored