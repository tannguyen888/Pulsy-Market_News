"""User API controller layer."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.controllers.entity_query import parse_q
from app.core.database import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import DeleteResponse, UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/entities/User", tags=["User"])


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    repo = UserRepository(db)
    return UserService(repo)


@router.get("", response_model=list[UserResponse])
def list_users(
    q: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    sort_by: str | None = Query(None),
    service: UserService = Depends(get_user_service),
):
    return service.list(parse_q(q), limit, skip, sort_by)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(item: UserCreate, service: UserService = Depends(get_user_service)):
    try:
        return service.create(item)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str, service: UserService = Depends(get_user_service)):
    if not (item := service.get_by_id(user_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return item


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: str,
    item: UserUpdate,
    service: UserService = Depends(get_user_service),
):
    try:
        if not (updated := service.update(user_id, item)):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return updated
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.delete("/{user_id}", response_model=DeleteResponse)
def delete_user(user_id: str, service: UserService = Depends(get_user_service)):
    if not service.delete(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return DeleteResponse(message="User deleted successfully")



