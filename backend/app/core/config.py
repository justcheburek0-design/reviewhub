"""
Core configuration for ReviewHub.
Uses pydantic-settings for environment-based configuration.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "ReviewHub"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=False, env="DEBUG")
    SECRET_KEY: str = Field(
        default="change-me-in-production-use-secure-random-key-32chars", env="SECRET_KEY"
    )
    API_KEY_SALT: str = Field(default="reviewhub-api-salt", env="API_KEY_SALT")

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://reviewhub:reviewhub@localhost:5432/reviewhub",
        env="DATABASE_URL",
    )
    DATABASE_POOL_SIZE: int = Field(default=20, env="DATABASE_POOL_SIZE")
    DATABASE_MAX_OVERFLOW: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")

    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")

    # JWT
    JWT_SECRET_KEY: str = Field(
        default="jwt-secret-change-in-production-env", env="JWT_SECRET_KEY"
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://reviewhub.io",
    ]

    ALLOWED_HOSTS: List[str] = ["*"]

    # Stripe
    STRIPE_SECRET_KEY: str = Field(default="", env="STRIPE_SECRET_KEY")
    STRIPE_WEBHOOK_SECRET: str = Field(default="", env="STRIPE_WEBHOOK_SECRET")
    STRIPE_PRICE_STARTER: str = Field(default="", env="STRIPE_PRICE_STARTER")
    STRIPE_PRICE_PRO: str = Field(default="", env="STRIPE_PRICE_PRO")
    STRIPE_PRICE_ENTERPRISE: str = Field(default="", env="STRIPE_PRICE_ENTERPRISE")

    # SendGrid
    SENDGRID_API_KEY: str = Field(default="", env="SENDGRID_API_KEY")
    SENDGRID_FROM_EMAIL: str = Field(default="noreply@reviewhub.io", env="SENDGRID_FROM_EMAIL")

    # OpenAI
    OPENAI_API_KEY: str = Field(default="", env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", env="OPENAI_MODEL")

    # Widget
    WIDGET_URL: str = Field(default="https://widget.reviewhub.io", env="WIDGET_URL")
    WIDGET_RATE_LIMIT_PER_MINUTE: int = 60

    # Rate Limiting
    RATE_LIMIT_DEFAULT: str = "100/minute"
    RATE_LIMIT_LOGIN: str = "5/minute"

    # File Upload
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_UPLOAD_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".gif", ".webp", ".pdf"]

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
