# MarketPulse Backend Guide A-Z (Easy Path)

This guide helps you build, run, and extend the project from zero to production-ready.
It is written as a practical checklist with reusable code templates.

## 1) Project Goal

MarketPulse backend provides:
- Entity APIs for NewsArticle, Bookmark, NotificationPreference, ChatMessage, User
- Auth APIs (JWT + OAuth login)
- AI news pipeline with scheduler
- SQLite by default, easy to move to Postgres

## 2) Folder Map You Need To Know

- `app/main.py`: app startup, router registration, scheduler start/stop
- `app/core/`: settings + database session
- `app/models/`: SQLAlchemy models
- `app/schemas/`: Pydantic request/response models
- `app/repositories/`: DB data access layer
- `app/services/`: business logic layer
- `app/controllers/`: API routes
- `app/data_processing/`: AI prompt, updater, scheduler, market data sources

## 3) Environment Setup

### 3.1 Install

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3.2 Configure env

Copy `.env.example` to `.env`, then fill real values:
- JWT secrets
- OpenRouter API key
- Google OAuth keys (if used)
- Scheduler flags

Important:
- Do not commit `.env`
- Keep `token.json` out of git

## 4) Run The App

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

API docs:
- http://127.0.0.1:8000/docs

## 5) Core Architecture Pattern

Each feature should follow:
1. model
2. schema
3. repository
4. service
5. controller
6. register router in `app/main.py`

This keeps code clean and easy to test.

## 6) Reusable Code Templates

### 6.1 Model Template

```python
# app/models/example_model.py
import uuid
from sqlalchemy import Column, String, DateTime, Boolean, func
from app.core.database import Base

class Example(Base):
    __tablename__ = "examples"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    created_date = Column(DateTime, nullable=False, server_default=func.now())
    updated_date = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, nullable=False, default=False)
```

### 6.2 Schema Template

```python
# app/schemas/example_schema.py
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ExampleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)

class ExampleUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)

class ExampleResponse(BaseModel):
    id: str
    name: str
    created_date: datetime
    updated_date: datetime

    model_config = ConfigDict(from_attributes=True)
```

### 6.3 Repository Template

```python
# app/repositories/example_repository.py
from sqlalchemy.orm import Session
from app.models.example_model import Example

class ExampleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: dict) -> Example:
        item = Example(**payload)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def get_by_id(self, item_id: str) -> Example | None:
        return self.db.query(Example).filter(Example.id == item_id, Example.is_deleted.is_(False)).first()
```

### 6.4 Service Template

```python
# app/services/example_service.py
from app.repositories.example_repository import ExampleRepository
from app.schemas.example_schema import ExampleCreate, ExampleUpdate

class ExampleService:
    def __init__(self, repo: ExampleRepository):
        self.repo = repo

    def create(self, payload: ExampleCreate):
        return self.repo.create(payload.model_dump())

    def update(self, item_id: str, payload: ExampleUpdate):
        item = self.repo.get_by_id(item_id)
        if not item:
            return None
        data = payload.model_dump(exclude_unset=True)
        for k, v in data.items():
            setattr(item, k, v)
        self.repo.db.commit()
        self.repo.db.refresh(item)
        return item
```

### 6.5 Controller Template

```python
# app/controllers/example_controller.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories.example_repository import ExampleRepository
from app.schemas.example_schema import ExampleCreate, ExampleResponse, ExampleUpdate
from app.services.example_service import ExampleService

router = APIRouter(prefix="/entities/Example", tags=["Example"])

def get_service(db: Session = Depends(get_db)) -> ExampleService:
    return ExampleService(ExampleRepository(db))

@router.post("", response_model=ExampleResponse, status_code=status.HTTP_201_CREATED)
def create(item: ExampleCreate, service: ExampleService = Depends(get_service)):
    return service.create(item)

@router.put("/{item_id}", response_model=ExampleResponse)
def update(item_id: str, item: ExampleUpdate, service: ExampleService = Depends(get_service)):
    updated = service.update(item_id, item)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return updated
```

### 6.6 Register Router

```python
# app/main.py
from app.controllers.example_controller import router as example_router
app.include_router(example_router, prefix="/api")
```

## 7) JWT Auth Template

Use current auth endpoints:
- `POST /api/auth/token`
- `POST /api/auth/oauth/login`
- `GET /api/auth/me`

Client usage:
1. get token
2. call API with `Authorization: Bearer <token>`

## 8) AI News Pipeline Template

Current pipeline:
- Prompt file: `app/data_processing/market_news_prompt.txt`
- Real market snapshot: `app/data_processing/market_data_sources.py`
- Updater: `app/data_processing/market_news_updater.py`
- Scheduler: `app/data_processing/market_news_scheduler.py`

Manual one-time run template:

```python
from app.data_processing.market_news_scheduler import run_market_news_once_now
inserted = run_market_news_once_now()
print("inserted", inserted)
```

## 9) Scheduler Market Time

Enable in `.env`:
- `MARKET_NEWS_SCHEDULER_ENABLED=true`
- `MARKET_NEWS_DAILY_LIMIT=100`

Behavior:
- Runs at defined market slots
- Auto prevents duplicate slot execution
- Daily insert cap applied in updater

## 10) Chatbot Intents Training Data

Intents file:
- `app/intents.json`

When adding new chatbot skill:
1. add a new `tag`
2. add multi-language `patterns`
3. add short actionable `responses`
4. map the tag to a backend action in your chatbot runtime

## 11) Test Checklist (Before Commit)

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m compileall app
```

Then verify:
- `/docs` loads
- auth endpoints work
- at least one entity CRUD works
- scheduler can run one-time manually

## 12) Production Notes

- Replace SQLite with Postgres
- Move in-memory login throttling to Redis
- Add structured logging and metrics
- Add retry/backoff for external market data providers
- Rotate all API keys and secrets regularly

## 13) Fast Learning Path (3 Days)

Day 1:
- run project, inspect `/docs`, test auth + one entity

Day 2:
- add one new feature using template (model -> controller)

Day 3:
- run AI updater + scheduler, verify DB output quality

---

If you follow this file top-down, you can build and extend the project quickly without guessing structure.
