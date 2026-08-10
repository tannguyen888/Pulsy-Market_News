"""Market data endpoints backed by real-time public sources."""

from fastapi import APIRouter, HTTPException, Query, status

from app.data_processing.market_data_sources import fetch_market_snapshot
from app.data_processing.market_news_updater import update_market_news

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/snapshot")
def get_market_snapshot():
    return fetch_market_snapshot()


@router.post("/news/refresh")
def refresh_market_news(limit: int | None = Query(None, ge=1, le=100)):
    try:
        inserted = update_market_news(limit)
        return {"inserted": inserted}
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Unable to refresh market news: {exc}",
        ) from exc
