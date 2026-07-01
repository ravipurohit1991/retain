"""FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app import __version__
from app.config import get_settings
from app.database import engine, get_db
from app.models import Base
from app.routers import articles, flashcards, review, stats, settings_router
from app.routers.settings_router import build_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on first run.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Retain",
    description=(
        "Self-hosted read-it-later that turns articles into spaced-repetition "
        "flashcards so you actually retain what you read."
    ),
    version=__version__,
    contact={"name": "Ravi Purushottam", "email": "ravi.purushottamrajpurohit@gmail.com"},
    license_info={"name": "MIT"},
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["meta"])
def root(db: Session = Depends(get_db)):
    # Report the live, DB-overridden AI settings, not just env defaults.
    live = build_settings(db)
    return {
        "name": "Retain",
        "version": __version__,
        "docs": "/docs",
        "ai_enabled": live.has_ai,
        "ai_provider": live.ai_provider,
    }


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


app.include_router(settings_router.router)
app.include_router(articles.router)
app.include_router(flashcards.router)
app.include_router(flashcards.decks_router)
app.include_router(review.router)
app.include_router(stats.router)