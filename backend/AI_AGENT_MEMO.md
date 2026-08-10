# AI Agent Memo - MarketPulse Backend

## Purpose
- Keep backend architecture decisions and change history in one place.
- Require every AI/code agent to check this memo before editing backend files.

## Agent Workflow
1. Read this file first before making backend changes.
2. Update the `Change Log` section immediately after each code change batch.
3. If data model or API contract changes, also update tests and migration notes here.
4. Before finalizing, verify current code still matches notes in this memo.

## Current Standards
- Framework: FastAPI + SQLAlchemy + Pydantic schemas.
- Config source: `.env` via `app/core/settings.py`.
- Migration: Alembic under `backend/alembic`.
- Test stack: pytest + FastAPI TestClient.
- Entity API style: Base44-compatible routes under `/api/entities/*`.
- Query style for list endpoints: `q` (JSON string), `limit`, `skip`, `sort_by`.
- Deletion strategy for entity endpoints: soft-delete using `is_deleted` and restore endpoints.

## Change Log
- 2026-07-04: Unified app config through `.env`, added shared settings loader.
- 2026-07-04: Included both routers in app (`/api/bookmarks`, `/api/newArticles`).
- 2026-07-04: Aligned `newArticle` model/schema/repository/service/controller fields.
- 2026-07-04: Added Alembic scaffolding and initial migration.
- 2026-07-04: Added backend tests for bookmark and new article controllers.
- 2026-07-04: Installed backend dependencies and verified live API calls for docs/bookmark/newArticle routes.
- 2026-07-11: Rebuilt backend entity layer to Python FastAPI endpoints compatible with Base44 entity contract.
- 2026-07-11: Added/updated entities: `NewsArticle`, `Bookmark`, `NotificationPreference`, `ChatMessage`, `User`.
- 2026-07-11: Added Base44-style endpoints under `/api/entities/{EntityName}` including list/create/get/update/delete.
- 2026-07-11: Added bulk operations (`POST /bulk`, `PUT /bulk`) and `PATCH /update-many` for NewsArticle/Bookmark/NotificationPreference/ChatMessage.
- 2026-07-11: Added restore endpoints with soft-delete implementation (`is_deleted`) for NewsArticle/Bookmark/NotificationPreference/ChatMessage.
- 2026-07-11: Added query helpers for dynamic filter + sorting and JSON `q` parsing in controllers.
- 2026-07-11: Wired all routers in `app/main.py` and validated runtime import (`import app.main` => ok).
- 2026-07-11: Fixed and standardized JWT utility in `app/config/createToken.py` (create/decode/Bearer extraction).
- 2026-07-11: Added JWT settings in `app/core/settings.py`: `jwt_secret_key`, `jwt_algorithm`, `jwt_access_token_expire_minutes` and backward compatibility for legacy `.env` key `SERCRET_KEY`.
- 2026-07-11: Added auth schemas and controller: `POST /api/auth/token` and `GET /api/auth/me`.
- 2026-07-11: Integrated auth router in `app/main.py` and validated token flow by smoke test.
- 2026-07-11: Hardened `POST /api/auth/token` with in-memory login attempt limiting and temporary lockout by identity+IP.
- 2026-07-11: Added auth throttle settings in `app/core/settings.py`: `login_attempts_limit`, `login_attempts_lockout_time_seconds`, `login_attempts_window_seconds`.
- 2026-07-11: Lockout behavior verified: after limit exceeded -> `429` with remaining lock duration in response detail.
- 2026-07-11: Rebuilt `app/config/OauthSetting.py` to remove hardcoded credentials and read Google OAuth config from environment settings.
- 2026-07-11: Sensitive values in `.env` were replaced with placeholders; added `.env.example` for safe onboarding.
- 2026-07-11: Added backend `.gitignore` entries for `.env` and `token.json` to avoid committing secrets and OAuth tokens.
- 2026-07-11: Updated auth endpoint for OAuth login: `POST /api/auth/oauth/login` now accepts Google `id_token`, verifies it, auto-creates user if needed, then returns JWT.
- 2026-07-11: Added Google token verification helper `verify_google_id_token` in `app/config/OauthSetting.py` and OAuth request schema `OAuthLoginRequest`.
- 2026-07-11: Added AI market-news pipeline under `app/data_processing/`:
- Prompt template: `market_news_prompt.txt` (VN market + Binance focus, JSON output contract)
- Updater: `market_news_updater.py` writes `NewsArticle` rows with category/priority/sentiment/tags normalization
- Scheduler: `market_news_scheduler.py` auto-runs by market slots in `Asia/Ho_Chi_Minh`
- Daily ingestion guardrail implemented: hard cap `MARKET_NEWS_DAILY_LIMIT` (default 100), dedupe by same-day title.
- Startup integration: scheduler starts/stops with app lifecycle when `MARKET_NEWS_SCHEDULER_ENABLED=true`.
- 2026-07-11: Added real market data connectors in `app/data_processing/market_data_sources.py`:
- Yahoo quotes: VNINDEX, gold, forex symbols via `MARKET_NEWS_YAHOO_SYMBOLS`
- Binance 24h ticker snapshots via `MARKET_NEWS_BINANCE_SYMBOLS`
- Updater now injects `REAL_MARKET_SNAPSHOT` into AI prompt to ground generation on real data.
- 2026-07-11: Added full onboarding guide `PROJECT_GUIDE_A_TO_Z.md` with step-by-step setup, architecture explanation, and reusable code templates (model/schema/repository/service/controller/scheduler).
- 2026-07-11: Integrated TensorFlow chatbot API flow:
- Training script fixed: `app/dataProcession/MLTraining.py`
- Singleton inference service added: `app/services/chatbot_intent_service.py`
- Chat endpoint added: `POST /api/chatbot/message`
- Note: current Python 3.14 environment does not support TensorFlow wheel; endpoint returns `503` with clear instruction to use Python 3.10/3.11 for TensorFlow runtime.

## Notes For Next Changes
- Keep schema response fields synchronized with SQLAlchemy models and enum constraints.
- If switching DB from SQLite to Postgres, replace simple `tags` JSON-string storage in `NewsArticle` with native JSON column + migration.
- Existing alembic migrations may not yet include new entity tables/columns; generate and apply migration before production deployment.
- Auth flow currently issues JWT by existing user identity (`email` or `user_id`) and does not include password verification yet.
- For production, set a strong `JWT_SECRET_KEY` (32+ chars) in `.env` to avoid weak-key warnings.
- Current throttling storage is process-local memory, so counters reset on restart and are not shared across replicas; migrate to Redis/DB if running multiple instances.
- Pylance may still show unresolved Google imports temporarily; runtime import check in project venv passed (`google-imports-ok`).
