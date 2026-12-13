"""
Application configuration using Pydantic Settings.
Loads environment variables from .env file.
"""
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ============================================================
    # Application
    # ============================================================
    APP_NAME: str = "AI Healthcare Tracking System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # ============================================================
    # Server
    # ============================================================
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ============================================================
    # Database
    # ============================================================
    DATABASE_URL: str = Field(..., description="PostgreSQL connection string")

    # ============================================================
    # Security
    # ============================================================
    SECRET_KEY: str = Field(..., min_length=32)

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        weak_keys = [
            "change-me", "secret", "your-secret-key",
            "dev-secret-key", "default", "your-secret-here"
        ]
        if v.lower() in weak_keys:
            raise ValueError(
                "SECRET_KEY is too weak. Generate a strong one with: "
                "python -c 'import secrets; print(secrets.token_urlsafe(32))'"
            )
        return v
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ============================================================
    # CORS
    # ============================================================
    ALLOWED_ORIGINS: str = "http://localhost:3000"

    # ============================================================
    # AI Configuration (Week 2)
    # ============================================================
    # Google Gemini (free tier - primary)
     # Google Gemini (free tier - primary)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-flash-latest"

    # OpenAI (optional - future)
    OPENAI_API_KEY: str = ""

    # AI Provider selection: "gemini" or "openai"
    AI_PROVIDER: str = "gemini"


    # ============================================================
    # File Upload
    # ============================================================
    MAX_UPLOAD_SIZE_MB: int = 10
    UPLOAD_DIR: str = "uploads"

    # ============================================================
    # Logging
    # ============================================================
    LOG_LEVEL: str = "INFO"

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse comma-separated origins into a list."""
        return [
            origin.strip()
            for origin in self.ALLOWED_ORIGINS.split(",")
            if origin.strip()
        ]

    @property
    def max_upload_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()