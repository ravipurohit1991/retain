"""Application configuration loaded from environment / .env."""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = "sqlite:///./retain.db"

    # AI provider configuration -----------------------------------------------
    ai_provider: str = "none"  # none | openai | ollama | custom
    ai_api_key: str = ""
    ai_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4o-mini"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    cors_origins: str = "http://localhost:5173,http://localhost:4173"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_base_url(self) -> str:
        if self.ai_provider == "ollama":
            return self.ollama_base_url.rstrip("/")
        return self.ai_base_url.rstrip("/")

    @property
    def resolved_model(self) -> str:
        if self.ai_provider == "ollama":
            return self.ollama_model
        return self.ai_model

    @property
    def has_ai(self) -> bool:
        return self.ai_provider not in ("none", "", None)


@lru_cache
def get_settings() -> Settings:
    return Settings()