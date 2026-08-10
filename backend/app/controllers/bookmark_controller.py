"""Bookmark API controller layer."""

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.controllers.entity_query import parse_q
from app.core.database import get_db
from app.repositories.bookmark_repository import BookmarkRepository
from app.schemas.bookmark_schema import (
    BookmarkCreate,
    BookmarkResponse,
    BookmarkUpdate,
    DeleteManyResponse,
    DeleteResponse,
    UpdateManyRequest,
    UpdateManyResponse,
)
from app.services.bookmark_service import BookmarkService

router = APIRouter(prefix="/entities/Bookmark", tags=["Bookmark"])


def get_bookmark_service(db: Session = Depends(get_db)) -> BookmarkService:
    repo = BookmarkRepository(db)
    return BookmarkService(repo)


@router.get("", response_model=list[BookmarkResponse])
def list_bookmarks(
    q: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    sort_by: str | None = Query(None),
    service: BookmarkService = Depends(get_bookmark_service),
):
    return service.list(parse_q(q), limit, skip, sort_by)


@router.post("", response_model=BookmarkResponse, status_code=status.HTTP_201_CREATED)
def create_bookmark(
    item: BookmarkCreate,
    service: BookmarkService = Depends(get_bookmark_service),
):
    return service.create(item)


@router.delete("", response_model=DeleteManyResponse)
def delete_many_bookmarks(
    filters: dict = Body(default_factory=dict),
    service: BookmarkService = Depends(get_bookmark_service),
):
    return DeleteManyResponse(deleted=service.delete_many(filters))


@router.post("/bulk", response_model=list[BookmarkResponse], status_code=status.HTTP_201_CREATED)
def bulk_create_bookmarks(
    items: list[BookmarkCreate],
    service: BookmarkService = Depends(get_bookmark_service),
):
    return service.bulk_create(items)


@router.put("/bulk", response_model=list[BookmarkResponse])
def bulk_update_bookmarks(
    items: list[dict],
    service: BookmarkService = Depends(get_bookmark_service),
):
    return service.bulk_update(items)


@router.patch("/update-many", response_model=UpdateManyResponse)
def update_many_bookmarks(
    req: UpdateManyRequest,
    service: BookmarkService = Depends(get_bookmark_service),
):
    return UpdateManyResponse(updated=service.update_many(req.q, req.data))


@router.get("/{bookmark_id}", response_model=BookmarkResponse)
def get_bookmark(
    bookmark_id: str,
    service: BookmarkService = Depends(get_bookmark_service),
):
    if not (data := service.get_by_id(bookmark_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    return data


@router.put("/{bookmark_id}", response_model=BookmarkResponse)
def update_bookmark(
    bookmark_id: str,
    item: BookmarkUpdate,
    service: BookmarkService = Depends(get_bookmark_service),
):
    if not (data := service.update(bookmark_id, item)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    return data


@router.delete("/{bookmark_id}", response_model=DeleteResponse)
def delete_bookmark(
    bookmark_id: str,
    service: BookmarkService = Depends(get_bookmark_service),
):
    if not service.delete(bookmark_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    return DeleteResponse(message="Bookmark deleted successfully")


@router.put("/{bookmark_id}/restore", response_model=BookmarkResponse)
def restore_bookmark(
    bookmark_id: str,
    service: BookmarkService = Depends(get_bookmark_service),
):
    if not (data := service.restore(bookmark_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    return data

           
        