"""AI-powered market news ingestion for NewsArticle table."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy import func

from app.core.database import SessionLocal
from app.core.settings import settings
from app.data_processing.market_data_sources import fetch_market_snapshot
from app.models.newArticle_model import NewsArticle

ALLOWED_CATEGORIES = {"stocks", "crypto", "gold", "forex"}
ALLOWED_PRIORITY = {"breaking", "high", "normal"}
ALLOWED_SENTIMENT = {"bullish", "bearish", "neutral"}
PROMPT_PATH = Path(__file__).with_name("market_news_prompt.txt")


def _load_prompt(max_items: int, market_snapshot: dict[str, Any]) -> str:
    template = PROMPT_PATH.read_text(encoding="utf-8")
    now_iso = datetime.now(timezone.utc).astimezone().isoformat()
    return template.format(
        max_items=max_items,
        now_iso=now_iso,
        market_snapshot_json=json.dumps(market_snapshot, ensure_ascii=False),
    )


def _extract_json_array(raw_content: str) -> list[dict[str, Any]]:
    text = raw_content.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.replace("json", "", 1).strip()

    parsed = json.loads(text)
    if isinstance(parsed, dict):
        parsed = parsed.get("articles", [])
    if not isinstance(parsed, list):
        raise ValueError("AI response is not a JSON array")
    return [item for item in parsed if isinstance(item, dict)]


def _normalize_article(item: dict[str, Any]) -> dict[str, Any] | None:
    title = str(item.get("title", "")).strip()[:255]
    summary = str(item.get("summary", "")).strip()
    category = str(item.get("category", "")).strip().lower()
    source = str(item.get("source", "")).strip()[:255]

    if not title or not summary or category not in ALLOWED_CATEGORIES or not source:
        return None

    priority = str(item.get("priority", "normal")).strip().lower()
    if priority not in ALLOWED_PRIORITY:
        priority = "normal"

    sentiment = str(item.get("sentiment", "neutral")).strip().lower()
    if sentiment not in ALLOWED_SENTIMENT:
        sentiment = "neutral"

    tags_raw = item.get("tags", [])
    tags = [str(tag).strip() for tag in tags_raw if str(tag).strip()] if isinstance(tags_raw, list) else []

    return {
        "title": title,
        "summary": summary,
        "category": category,
        "source": source,
        "source_url": str(item.get("source_url") or "").strip() or None,
        "image_url": str(item.get("image_url") or "").strip() or None,
        "priority": priority,
        "sentiment": sentiment,
        "tags": tags,
    }


def _call_ai(prompt: str, max_items: int) -> list[dict[str, Any]]:
    api_key = settings.effective_openrouter_api_key
    if not api_key:
        raise RuntimeError("OpenRouter API key is missing")

    payload = {
        "model": settings.openrouter_model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": "You are a strict JSON generator."},
            {"role": "user", "content": prompt},
        ],
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": settings.openrouter_app_url,
        "X-Title": settings.openrouter_app_name,
    }

    with httpx.Client(timeout=60.0) as client:
        response = client.post(
            f"{settings.openrouter_base_url.rstrip('/')}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"]
    articles = _extract_json_array(content)
    return articles[:max_items]


def _build_fallback_articles(market_snapshot: dict[str, Any], max_items: int) -> list[dict[str, Any]]:
    fallback: list[dict[str, Any]] = []

    for symbol, item in (market_snapshot.get("binance") or {}).items():
        change = float(item.get("price_change_percent") or 0)
        sentiment = "bullish" if change > 0.5 else "bearish" if change < -0.5 else "neutral"
        priority = "high" if abs(change) >= 2 else "normal"
        direction = "tang" if change >= 0 else "giam"
        price = item.get("last_price")
        fallback.append(
            {
                "title": f"{symbol} {direction} {abs(change):.2f}% trong 24h",
                "summary": f"{symbol} bien dong {change:.2f}% trong 24h tren Binance, gia hien tai khoang {price}.",
                "category": "crypto",
                "source": "Binance",
                "source_url": f"https://www.binance.com/en/trade/{symbol}",
                "image_url": None,
                "priority": priority,
                "sentiment": sentiment,
                "tags": [symbol, "binance", "24h"],
            }
        )

    yahoo_items = market_snapshot.get("yahoo") or {}
    vietnam_symbols = [symbol for symbol in yahoo_items if symbol == "^VNINDEX"]
    if vietnam_symbols:
        vn_item = yahoo_items["^VNINDEX"]
        change = float(vn_item.get("change_percent") or 0)
        fallback.append(
            {
                "title": "VNINDEX phản ứng mạnh trước diễn biến thị trường chứng khoán Việt Nam",
                "summary": f"VNINDEX đang biên động {change:.2f}% với mức giá hiện tại khoảng {vn_item.get('price')}. Đây là tín hiệu quan trọng cho nhà đầu tư theo dõi diễn biến thị trường nội địa trong ngày.",
                "category": "stocks",
                "source": "Vietstock",
                "source_url": None,
                "image_url": None,
                "priority": "high" if abs(change) >= 1 else "normal",
                "sentiment": "bullish" if change > 0.3 else "bearish" if change < -0.3 else "neutral",
                "tags": ["VNINDEX", "chứng khoán", "việt nam", "thị trường"],
            }
        )
    else:
        fallback.append(
            {
                "title": "Thị trường chứng khoán Việt Nam cần theo dõi diễn biến thanh khoản và tâm lý nhà đầu tư",
                "summary": "VNINDEX và các mã vốn lớn đang được quan sát chặt chẽ do ảnh hưởng từ dòng tiền nội địa và biến động toàn cầu. Đây là một tin nền cho phân tích chứng khoán Việt Nam.",
                "category": "stocks",
                "source": "Vietstock",
                "source_url": None,
                "image_url": None,
                "priority": "normal",
                "sentiment": "neutral",
                "tags": ["VNINDEX", "chứng khoán", "việt nam", "thị trường"],
            }
        )

    if any(symbol in yahoo_items for symbol in ["GC=F", "EURUSD=X", "USDVND=X"]):
        gold_item = yahoo_items.get("GC=F") or {}
        gold_change = float(gold_item.get("change_percent") or 0)
        fallback.append(
            {
                "title": "Giá vàng biến động theo kỳ vọng lãi suất và dòng tiền",
                "summary": f"Giá vàng đang dịch chuyển {gold_change:.2f}% với mức giá hiện tại khoảng {gold_item.get('price')}, phản ánh diễn biến lợi suất và tâm lý đầu tư toàn cầu.",
                "category": "gold",
                "source": "Kitco",
                "source_url": None,
                "image_url": None,
                "priority": "high" if abs(gold_change) >= 1 else "normal",
                "sentiment": "bullish" if gold_change > 0.3 else "bearish" if gold_change < -0.3 else "neutral",
                "tags": ["vàng", "gold", "lãi suất"],
            }
        )

        forex_item = yahoo_items.get("EURUSD=X") or {}
        forex_change = float(forex_item.get("change_percent") or 0)
        fallback.append(
            {
                "title": "Forex điều chỉnh khi thị trường chờ dữ liệu kinh tế",
                "summary": f"EURUSD đang biến động {forex_change:.2f}% theo mức giá hiện tại khoảng {forex_item.get('price')}, cho thấy áp lực điều chỉnh trên thị trường ngoại hối.",
                "category": "forex",
                "source": "FXStreet",
                "source_url": None,
                "image_url": None,
                "priority": "normal",
                "sentiment": "bullish" if forex_change > 0.3 else "bearish" if forex_change < -0.3 else "neutral",
                "tags": ["forex", "EURUSD", "ngoại hối"],
            }
        )

    return fallback[:max_items]


def update_market_news(max_items: int | None = None) -> int:
    """Fetch and insert latest market news into DB.

    Returns number of inserted records.
    """
    per_run_limit = min(max_items or settings.market_news_max_batch_size, settings.market_news_daily_limit)
    market_snapshot = fetch_market_snapshot()
    prompt = _load_prompt(per_run_limit, market_snapshot)
    try:
        ai_articles = _call_ai(prompt, per_run_limit)
    except Exception:  # noqa: BLE001
        ai_articles = _build_fallback_articles(market_snapshot, per_run_limit)

    normalized: list[dict[str, Any]] = []
    for article in ai_articles:
        if cleaned := _normalize_article(article):
            normalized.append(cleaned)

    now_utc = datetime.now(timezone.utc)
    today_iso = now_utc.date().isoformat()

    inserted = 0
    with SessionLocal() as db:
        todays_count = (
            db.query(NewsArticle)
            .filter(NewsArticle.is_deleted.is_(False), func.date(NewsArticle.created_date) == today_iso)
            .count()
        )
        remaining = max(settings.market_news_daily_limit - todays_count, 0)
        if remaining <= 0:
            return 0

        todays_titles = {
            row[0].strip().lower()
            for row in (
                db.query(NewsArticle.title)
                .filter(NewsArticle.is_deleted.is_(False), func.date(NewsArticle.created_date) == today_iso)
                .all()
            )
            if row[0]
        }

        for item in normalized:
            if inserted >= remaining:
                break
            title_key = item["title"].strip().lower()
            if title_key in todays_titles:
                continue

            db_item = NewsArticle(
                title=item["title"],
                summary=item["summary"],
                category=item["category"],
                source=item["source"],
                source_url=item["source_url"],
                image_url=item["image_url"],
                priority=item["priority"],
                sentiment=item["sentiment"],
                tags=json.dumps(item["tags"], ensure_ascii=False),
                created_by_id="market-ai-scheduler",
            )
            db.add(db_item)
            todays_titles.add(title_key)
            inserted += 1

        db.commit()

    return inserted
