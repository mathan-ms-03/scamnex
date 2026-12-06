from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SCAMNEX"
    APP_ENV: str = "development"
    APP_URL: str = "http://localhost:3000"
    API_BASE_URL: str = "http://localhost:8000"
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000,https://mathan-ms-03.github.io"

    JWT_SECRET_KEY: str = "scamnex-dev-secret-change-in-production-64-chars-minimum-0001"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    SESSION_COOKIE_SECURE: bool = False

    DATABASE_URL: str = "sqlite:///./scamnex.db"

    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    GOOGLE_SAFE_BROWSING_API_KEY: str = ""
    VIRUSTOTAL_API_KEY: str = ""
    URLSCAN_API_KEY: str = ""

    ENABLE_DEMO_MODE: bool = True
    ALLOW_LIVE_REDIRECT_PROBE: bool = True
    MAX_UPLOAD_SIZE_MB: int = 8
    DEFAULT_SCAN_RETENTION_DAYS: int = 30
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 90

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
