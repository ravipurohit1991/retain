"""SQLAlchemy ORM models."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Deck(Base):
    __tablename__ = "decks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)

    flashcards: Mapped[list["Flashcard"]] = relationship(
        back_populates="deck", cascade="all, delete-orphan"
    )
    articles: Mapped[list["Article"]] = relationship(back_populates="deck")


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    title: Mapped[str] = mapped_column(String(500), default="")
    author: Mapped[str] = mapped_column(String(300), default="")
    byline: Mapped[str] = mapped_column(String(300), default="")
    content_html: Mapped[str] = mapped_column(Text, default="")
    content_text: Mapped[str] = mapped_column(Text, default="")
    excerpt: Mapped[str] = mapped_column(Text, default="")
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    favicon: Mapped[str] = mapped_column(String(2048), default="")

    # status: saved | fetched | error
    status: Mapped[str] = mapped_column(String(20), default="saved")
    error: Mapped[str] = mapped_column(Text, default="")

    deck_id: Mapped[int | None] = mapped_column(
        ForeignKey("decks.id", ondelete="SET NULL"), nullable=True
    )
    cards_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    archived: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=_utcnow, onupdate=_utcnow
    )

    deck: Mapped[Deck | None] = relationship(back_populates="articles")
    flashcards: Mapped[list["Flashcard"]] = relationship(
        back_populates="article", cascade="all, delete-orphan"
    )


class Flashcard(Base):
    __tablename__ = "flashcards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    article_id: Mapped[int | None] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"), nullable=True
    )
    deck_id: Mapped[int | None] = mapped_column(
        ForeignKey("decks.id", ondelete="SET NULL"), nullable=True
    )

    front: Mapped[str] = mapped_column(Text, nullable=False)
    back: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(20), default="manual")  # ai | manual

    # SM-2 state -------------------------------------------------------------
    ease: Mapped[float] = mapped_column(Float, default=2.5)
    interval_days: Mapped[int] = mapped_column(Integer, default=0)
    repetitions: Mapped[int] = mapped_column(Integer, default=0)
    due: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    last_reviewed: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    suspended: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)

    article: Mapped[Article | None] = relationship(back_populates="flashcards")
    deck: Mapped[Deck | None] = relationship(back_populates="flashcards")
    reviews: Mapped[list["ReviewLog"]] = relationship(
        back_populates="flashcard", cascade="all, delete-orphan"
    )


class ReviewLog(Base):
    __tablename__ = "review_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    flashcard_id: Mapped[int] = mapped_column(
        ForeignKey("flashcards.id", ondelete="CASCADE"), nullable=False
    )
    # quality 0..5 (SM-2)
    quality: Mapped[int] = mapped_column(Integer, nullable=False)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    interval_after: Mapped[int] = mapped_column(Integer, default=0)
    ease_after: Mapped[float] = mapped_column(Float, default=2.5)

    flashcard: Mapped[Flashcard] = relationship(back_populates="reviews")


class Setting(Base):
    """Key/value store for runtime settings (mirror of env, editable in UI)."""
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")

    @classmethod
    def get(cls, db: Session, key: str, default: str = "") -> str:
        row = db.query(cls).filter(cls.key == key).first()
        return row.value if row else default

    @classmethod
    def set(cls, db: Session, key: str, value: str) -> None:
        row = db.query(cls).filter(cls.key == key).first()
        if row:
            row.value = value
        else:
            db.add(cls(key=key, value=value))


# Re-export func for convenience in other modules
__all__ = ["Base", "Deck", "Article", "Flashcard", "ReviewLog", "Setting", "func"]