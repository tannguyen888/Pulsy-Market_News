"""Application settings loaded from environment."""

import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./marketpulse.db"
    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    app_name: str = "MarketPulse API"
    app_version: str = "1.0.0"
    jwt_secret_key: str = "change-me-in-env"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60
    login_attempts_limit: int = 5
    login_attempts_lockout_time_seconds: int = 300
    login_attempts_window_seconds: int = 300
    google_client_id: str = ""
    google_client_secret: str = ""
    google_scopes: str = "https://www.googleapis.com/auth/gmail.readonly"
    google_token_file: str = "token.json"
    google_oauth_local_server_port: int = 0
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openai/gpt-4o-mini"
    openrouter_api_key: str = ""
    openrouter_app_name: str = "MarketPulse"
    openrouter_app_url: str = "https://example.com"
    market_news_scheduler_enabled: bool = False
    market_news_timezone: str = "Asia/Ho_Chi_Minh"
    market_news_daily_limit: int = 100
    market_news_max_batch_size: int = 25
    market_news_yahoo_symbols: str = "^VNINDEX,GC=F,EURUSD=X,USDVND=X"
    market_news_binance_symbols: str = "BTCUSDT,ETHUSDT,BNBUSDT,SOLUSDT"

    @property
    def effective_jwt_secret_key(self) -> str:
        legacy = os.getenv("SERCRET_KEY")
        if self.jwt_secret_key != "change-me-in-env":
            return self.jwt_secret_key
        return legacy or self.jwt_secret_key

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def google_scopes_list(self) -> list[str]:
        return [scope.strip() for scope in self.google_scopes.split(",") if scope.strip()]

    @staticmethod
    def _resolve_env_value(value: str | None) -> str:
        if not value:
            return ""

        text = str(value).strip()
        if not text:
            return ""

        if text.startswith("${") and text.endswith("}"):
            inner = text[2:-1]
            if ":" in inner:
                env_name, default_value = inner.split(":", 1)
                resolved = os.getenv(env_name, default_value)
                return str(resolved).strip()
            return str(os.getenv(inner, "")).strip()

        return text

    @property
    def effective_openrouter_api_key(self) -> str:
        return self._resolve_env_value(
            self.openrouter_api_key
            or os.getenv("OPENROUTER_API_KEY", "")
            or os.getenv("openrouter.api-key", "")
            or os.getenv("AI_API_KEY", "")
        )

    @property
    def market_news_yahoo_symbols_list(self) -> list[str]:
        return [symbol.strip() for symbol in self.market_news_yahoo_symbols.split(",") if symbol.strip()]

    @property
    def market_news_binance_symbols_list(self) -> list[str]:
        return [symbol.strip().upper() for symbol in self.market_news_binance_symbols.split(",") if symbol.strip()]


settings = Settings()
