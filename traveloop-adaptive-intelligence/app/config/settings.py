"""
Traveloop Adaptive Intelligence Engine
config/settings.py

Centralized settings loaded from environment variables.
Uses pydantic-settings for strong typing and validation.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List
import os


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    Override any value by setting the corresponding env var.
    """

    # ── App Info ─────────────────────────────────────────────
    app_title: str = "Traveloop Adaptive Intelligence Engine"
    app_version: str = "1.0.0"
    app_description: str = (
        "A plug-and-play AI intelligence layer for the Traveloop travel platform. "
        "Provides personality analysis, trip intelligence, budget prediction, "
        "itinerary adaptation, and unified travel insights."
    )
    app_env: str = Field(default="development", alias="APP_ENV")
    app_debug: bool = Field(default=True, alias="APP_DEBUG")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")

    # ── AI Provider ───────────────────────────────────────────
    # Supported: "openai" | "gemini" | "openrouter"
    ai_provider: str = Field(default="openrouter", alias="AI_PROVIDER")

    # OpenAI
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o", alias="OPENAI_MODEL")

    # Google Gemini
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-1.5-pro", alias="GEMINI_MODEL")

    # OpenRouter (free models available — https://openrouter.ai)
    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field(
        default="meta-llama/llama-3.3-70b-instruct:free",
        alias="OPENROUTER_MODEL",
    )

    # ── AI Engine Tuning ──────────────────────────────────────
    ai_temperature: float = Field(default=0.3, alias="AI_TEMPERATURE")
    ai_max_tokens: int = Field(default=4096, alias="AI_MAX_TOKENS")
    ai_timeout_seconds: int = Field(default=60, alias="AI_TIMEOUT_SECONDS")
    ai_max_retries: int = Field(default=3, alias="AI_MAX_RETRIES")

    # ── Logging ───────────────────────────────────────────────
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")  # json | text

    # ── CORS ──────────────────────────────────────────────────
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        alias="CORS_ORIGINS",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # ── Rate Limiting ─────────────────────────────────────────
    rate_limit_enabled: bool = Field(default=False, alias="RATE_LIMIT_ENABLED")
    rate_limit_requests: int = Field(default=100, alias="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, alias="RATE_LIMIT_WINDOW")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore"
    )


# ── Singleton instance ────────────────────────────────────────
# Import this object everywhere: from app.config.settings import settings
settings = Settings()
