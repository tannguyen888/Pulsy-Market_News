"""Application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.controllers.auth_controller import router as auth_router
from app.controllers.bookmark_controller import router as bookmark_router
from app.controllers.chat_message_controller import router as chat_message_router
from app.controllers.chatbot_controller import router as chatbot_router
from app.controllers.market_controller import router as market_router
from app.controllers.newArticle_controller import router as new_article_router
from app.controllers.notification_controller import router as notification_router
from app.controllers.user_controller import router as user_router
from app.core.database import Base, engine
from app.core.settings import settings
from app.data_processing.market_news_scheduler import start_market_news_scheduler, stop_market_news_scheduler

# Ensure SQLAlchemy models are imported before metadata creation.
from app.models.bookmark_model import Bookmark  # noqa: F401
from app.models.chat_message_model import ChatMessage  # noqa: F401
from app.models.NotificationPreference_model import NotificationPreference  # noqa: F401
from app.models.newArticle_model import NewsArticle  # noqa: F401
from app.models.user_model import User  # noqa: F401

app = FastAPI(title=settings.app_name, version=settings.app_version)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    if settings.market_news_scheduler_enabled:
        start_market_news_scheduler()


@app.on_event("shutdown")
def on_shutdown() -> None:
    stop_market_news_scheduler()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bookmark_router, prefix="/api")
app.include_router(new_article_router, prefix="/api")
app.include_router(notification_router, prefix="/api")
app.include_router(chat_message_router, prefix="/api")
app.include_router(chatbot_router, prefix="/api")
app.include_router(market_router, prefix="/api")
app.include_router(user_router, prefix="/api")
app.include_router(auth_router, prefix="/api")