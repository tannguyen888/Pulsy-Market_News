"""Time-based scheduler for automated market news updates."""

from __future__ import annotations

from contextlib import suppress
import threading
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.settings import settings
from app.data_processing.market_news_updater import update_market_news

_VN_STOCK_SLOTS = {"09:20", "10:30", "11:20", "13:30", "14:30", "15:05"}
_BINANCE_SLOTS = {"00:05", "04:05", "08:05", "12:05", "16:05", "20:05"}

_scheduler_thread: threading.Thread | None = None
_stop_event = threading.Event()
_executed_slots: set[str] = set()
_state_lock = threading.Lock()


def _should_run_now(now_local: datetime) -> bool:
    hhmm = now_local.strftime("%H:%M")
    weekday = now_local.weekday()  # 0=Mon
    is_weekday = weekday < 5
    return (is_weekday and hhmm in _VN_STOCK_SLOTS) or (hhmm in _BINANCE_SLOTS)


def _slot_key(now_local: datetime) -> str:
    return now_local.strftime("%Y-%m-%d %H:%M")


def _cleanup_old_slots(today_prefix: str) -> None:
    stale = [key for key in _executed_slots if not key.startswith(today_prefix)]
    for key in stale:
        _executed_slots.discard(key)


def _loop() -> None:
    try:
        tz = ZoneInfo(settings.market_news_timezone)
    except ZoneInfoNotFoundError:
        tz = timezone.utc

    while not _stop_event.is_set():
        now_local = datetime.now(tz)
        key = _slot_key(now_local)
        today_prefix = now_local.strftime("%Y-%m-%d")

        with _state_lock:
            _cleanup_old_slots(today_prefix)
            should_run = _should_run_now(now_local) and key not in _executed_slots
            if should_run:
                _executed_slots.add(key)

        if should_run:
            with suppress(Exception):
                update_market_news()

        # Check twice per minute to keep exact market minute execution.
        _stop_event.wait(30)


def start_market_news_scheduler() -> None:
    global _scheduler_thread
    if _scheduler_thread and _scheduler_thread.is_alive():
        return

    _stop_event.clear()
    _scheduler_thread = threading.Thread(target=_loop, name="market-news-scheduler", daemon=True)
    _scheduler_thread.start()


def stop_market_news_scheduler() -> None:
    global _scheduler_thread
    _stop_event.set()
    if _scheduler_thread and _scheduler_thread.is_alive():
        _scheduler_thread.join(timeout=2)
    _scheduler_thread = None


def run_market_news_once_now() -> int:
    """Manual helper for ad-hoc trigger/testing."""
    return update_market_news()
