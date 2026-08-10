"""NewsArticle API controller layer."""

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.controllers.entity_query import parse_q
from app.core.database import get_db
from app.repositories.newArticle_repository import NewArticleRepository
from app.schemas.newArticle_schema import (
    DeleteManyResponse,
    DeleteResponse,
    NewsArticleCreate,
    NewsArticleResponse,
    NewsArticleUpdate,
    UpdateManyRequest,
    UpdateManyResponse,
)
from app.services.newArticle_service import NewArticleService

router = APIRouter(prefix="/entities/NewsArticle", tags=["NewsArticle"])


def get_new_article_service(db: Session = Depends(get_db)) -> NewArticleService:
    repo = NewArticleRepository(db)
    return NewArticleService(repo)


@router.get("", response_model=list[NewsArticleResponse])
def list_news_articles(
    q: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    sort_by: str | None = Query(None),
    service: NewArticleService = Depends(get_new_article_service),
):
    return service.list(parse_q(q), limit, skip, sort_by)


@router.post("", response_model=NewsArticleResponse, status_code=status.HTTP_201_CREATED)
def create_news_article(
    item: NewsArticleCreate,
    service: NewArticleService = Depends(get_new_article_service),
):
    return service.create(item)


@router.delete("", response_model=DeleteManyResponse)
def delete_many_news_articles(
    filters: dict = Body(default_factory=dict),
    service: NewArticleService = Depends(get_new_article_service),
):
    return DeleteManyResponse(deleted=service.delete_many(filters))


@router.post("/bulk", response_model=list[NewsArticleResponse], status_code=status.HTTP_201_CREATED)
def bulk_create_news_articles(
    items: list[NewsArticleCreate],
    service: NewArticleService = Depends(get_new_article_service),
):
    return service.bulk_create(items)


@router.put("/bulk", response_model=list[NewsArticleResponse])
def bulk_update_news_articles(
    items: list[dict],
    service: NewArticleService = Depends(get_new_article_service),
):
    return service.bulk_update(items)


@router.patch("/update-many", response_model=UpdateManyResponse)
def update_many_news_articles(
    req: UpdateManyRequest,
    service: NewArticleService = Depends(get_new_article_service),
):
    return UpdateManyResponse(updated=service.update_many(req.q, req.data))


@router.get("/{news_article_id}", response_model=NewsArticleResponse)
def get_news_article(
    news_article_id: str,
    service: NewArticleService = Depends(get_new_article_service),
):
    if not (item := service.get_by_id(news_article_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NewsArticle not found")
    return item


@router.put("/{news_article_id}", response_model=NewsArticleResponse)
def update_news_article(
    news_article_id: str,
    item: NewsArticleUpdate,
    service: NewArticleService = Depends(get_new_article_service),
):
    if not (updated := service.update(news_article_id, item)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NewsArticle not found")
    return updated


@router.delete("/{news_article_id}", response_model=DeleteResponse)
def delete_news_article(
    news_article_id: str,
    service: NewArticleService = Depends(get_new_article_service),
):
    if not service.delete(news_article_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NewsArticle not found")
    return DeleteResponse(message="NewsArticle deleted successfully")


@router.put("/{news_article_id}/restore", response_model=NewsArticleResponse)
def restore_news_article(
    news_article_id: str,
    service: NewArticleService = Depends(get_new_article_service),
):
    if not (restored := service.restore(news_article_id)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NewsArticle not found")
    return restored

