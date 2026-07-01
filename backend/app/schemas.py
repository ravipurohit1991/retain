"""Pydantic request/response schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


# ---- Decks -----------------------------------------------------------------
class DeckBase(BaseModel):
    name: str = Field(..., max_length=200)
    description: str = ""


class DeckCreate(DeckBase):
    pass


class DeckOut(DeckBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    card_count: int = 0
    due_count: int = 0


# ---- Articles --------------------------------------------------------------
class ArticleCreate(BaseModel):
    url: str
    deck_id: Optional[int] = None
    generate_cards: bool = True


class ArticleUpdate(BaseModel):
    deck_id: Optional[int] = None
    archived: Optional[bool] = None
    title: Optional[str] = None


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    title: str
    author: str
    byline: str
    excerpt: str
    word_count: int
    favicon: str
    status: str
    error: str
    deck_id: Optional[int]
    cards_generated: bool
    archived: bool
    created_at: datetime
    updated_at: datetime
    card_count: int = 0


class ArticleDetail(ArticleOut):
    content_html: str
    content_text: str


# ---- Flashcards ------------------------------------------------------------
class FlashcardCreate(BaseModel):
    front: str
    back: str
    deck_id: Optional[int] = None
    article_id: Optional[int] = None


class FlashcardUpdate(BaseModel):
    front: Optional[str] = None
    back: Optional[str] = None
    deck_id: Optional[int] = None
    suspended: Optional[bool] = None


class FlashcardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    article_id: Optional[int]
    deck_id: Optional[int]
    front: str
    back: str
    source: str
    ease: float
    interval_days: int
    repetitions: int
    due: datetime
    last_reviewed: Optional[datetime]
    suspended: bool
    created_at: datetime


class ReviewSubmit(BaseModel):
    quality: int = Field(..., ge=0, le=5, description="0=blackout..5=perfect")


class ReviewResult(BaseModel):
    card: FlashcardOut
    interval_days: int
    ease: float
    next_due: datetime


# ---- Stats -----------------------------------------------------------------
class StatsOut(BaseModel):
    total_cards: int
    due_cards: int
    total_articles: int
    reviews_today: int
    reviews_7d: int
    streak_days: int
    retention_rate: float
    cards_by_day: list[dict]


# ---- Settings --------------------------------------------------------------
class AISettings(BaseModel):
    ai_provider: str = "none"
    ai_api_key: str = ""
    ai_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"


class AISettingsOut(AISettings):
    has_ai: bool
    api_key_set: bool


class GenerateRequest(BaseModel):
    max_cards: int = Field(8, ge=1, le=30)