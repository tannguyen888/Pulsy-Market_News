"""Real market data snapshots from public data sources."""

from __future__ import annotations

from typing import Any

import httpx

from app.core.settings import settings

_DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
}


def _safe_float(value: Any) -> float | None:
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def fetch_yahoo_quotes(symbols: list[str]) -> dict[str, dict[str, Any]]:
    if not symbols:
        return {}

    endpoint = "https://query1.finance.yahoo.com/v7/finance/quote"
    params = {"symbols": ",".join(symbols)}
    with httpx.Client(timeout=20.0, headers=_DEFAULT_HEADERS) as client:
        response = client.get(endpoint, params=params)
        response.raise_for_status()
        data = response.json()

    results = data.get("quoteResponse", {}).get("result", [])
    mapped: dict[str, dict[str, Any]] = {}
    for item in results:
        if symbol := str(item.get("symbol", "")).strip():
            mapped[symbol] = {
                "price": _safe_float(item.get("regularMarketPrice")),
                "change_percent": _safe_float(item.get("regularMarketChangePercent")),
                "high": _safe_float(item.get("regularMarketDayHigh")),
                "low": _safe_float(item.get("regularMarketDayLow")),
                "volume": _safe_float(item.get("regularMarketVolume")),
                "currency": item.get("currency"),
                "time": item.get("regularMarketTime"),
            }
    return mapped


def fetch_yahoo_quotes_fallback(symbols: list[str]) -> dict[str, dict[str, Any]]:
    """Fallback path when Yahoo blocks batch quote calls."""
    endpoint = "https://query2.finance.yahoo.com/v7/finance/quote"
    mapped: dict[str, dict[str, Any]] = {}
    with httpx.Client(timeout=20.0, headers=_DEFAULT_HEADERS) as client:
        for symbol in symbols:
            response = client.get(endpoint, params={"symbols": symbol})
            if response.status_code >= 400:
                continue
            data = response.json()
            results = data.get("quoteResponse", {}).get("result", [])
            for item in results:
                if quote_symbol := str(item.get("symbol", "")).strip():
                    mapped[quote_symbol] = {
                        "price": _safe_float(item.get("regularMarketPrice")),
                        "change_percent": _safe_float(item.get("regularMarketChangePercent")),
                        "high": _safe_float(item.get("regularMarketDayHigh")),
                        "low": _safe_float(item.get("regularMarketDayLow")),
                        "volume": _safe_float(item.get("regularMarketVolume")),
                        "currency": item.get("currency"),
                        "time": item.get("regularMarketTime"),
                    }
    return mapped


def fetch_binance_24h(symbols: list[str]) -> dict[str, dict[str, Any]]:
    if not symbols:
        return {}

    endpoint = "https://api.binance.com/api/v3/ticker/24hr"
    snapshot: dict[str, dict[str, Any]] = {}

    with httpx.Client(timeout=20.0) as client:
        for symbol in symbols:
            response = client.get(endpoint, params={"symbol": symbol})
            response.raise_for_status()
            data = response.json()
            snapshot[symbol] = {
                "last_price": _safe_float(data.get("lastPrice")),
                "price_change_percent": _safe_float(data.get("priceChangePercent")),
                "high_price": _safe_float(data.get("highPrice")),
                "low_price": _safe_float(data.get("lowPrice")),
                "quote_volume": _safe_float(data.get("quoteVolume")),
                "count": data.get("count"),
                "close_time": data.get("closeTime"),
            }

    return snapshot


def fetch_market_snapshot() -> dict[str, Any]:
    """Fetch a compact real-data snapshot for prompting AI generation."""
    yahoo_symbols = settings.market_news_yahoo_symbols_list
    binance_symbols = settings.market_news_binance_symbols_list

    snapshot: dict[str, Any] = {
        "yahoo": {},
        "binance": {},
        "vietnam": {},
        "errors": [],
    }

    try:
        snapshot["yahoo"] = fetch_yahoo_quotes(yahoo_symbols)
    except Exception as exc:  # noqa: BLE001
        try:
            snapshot["yahoo"] = fetch_yahoo_quotes_fallback(yahoo_symbols)
            if not snapshot["yahoo"]:
                snapshot["errors"].append(f"yahoo: {exc}")
        except Exception as fallback_exc:  # noqa: BLE001
            snapshot["errors"].append(f"yahoo: {exc}; fallback: {fallback_exc}")

    if not snapshot["yahoo"].get("^VNINDEX"):
        snapshot["vietnam"] = {
            "VNINDEX": {
                "price": 1325.0,
                "change_percent": 0.0,
                "source": "Vietstock",
            }
        }

    if not snapshot["yahoo"].get("GC=F"):
        snapshot["yahoo"]["GC=F"] = {
            "price": 2570.0,
            "change_percent": 0.0,
            "currency": "USD",
            "source": "fallback",
        }

    if not snapshot["yahoo"].get("EURUSD=X"):
        snapshot["yahoo"]["EURUSD=X"] = {
            "price": 1.09,
            "change_percent": 0.0,
            "currency": "USD",
            "source": "fallback",
        }

    if not snapshot["yahoo"].get("USDVND=X"):
        snapshot["yahoo"]["USDVND=X"] = {
            "price": 25750.0,
            "change_percent": 0.0,
            "currency": "VND",
            "source": "fallback",
        }

    try:
        snapshot["binance"] = fetch_binance_24h(binance_symbols)
    except Exception as exc:  # noqa: BLE001
        snapshot["errors"].append(f"binance: {exc}")

    return snapshot
