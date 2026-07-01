"""Articles router — save URLs, fetch/parse, generate flashcards."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app import models, schemas
from app.ai import generate_cards
from app.config import get_settings
from app.database import get_db
from app.readability import fetch_article
from app.routers.settings_router import build_settings

router = APIRouter(prefix="/articles", tags=["articles"])
settings = get_settings()  # env defaults; DB overrides merged per-request


def _article_to_out(article: models.Article, db: Session) -> schemas.ArticleOut:
    card_count = db.query(func.count(models.Flashcard.id)).filter(
        models.Flashcard.article_id == article.id
    ).scalar() or 0
    return schemas.ArticleOut(
        id=article.id,
        url=article.url,
        title=article.title,
        author=article.author,
        byline=article.byline,
        excerpt=article.excerpt,
        word_count=article.word_count,
        favicon=article.favicon,
        status=article.status,
        error=article.error,
        deck_id=article.deck_id,
        cards_generated=article.cards_generated,
        archived=article.archived,
        created_at=article.created_at,
        updated_at=article.updated_at,
        card_count=card_count,
    )


@router.post("", response_model=schemas.ArticleOut, status_code=201)
def create_article(payload: schemas.ArticleCreate, db: Session = Depends(get_db)):
    """Save a URL. Optionally fetch content and auto-generate flashcards."""
    url = payload.url.strip()
    if not url:
        raise HTTPException(400, "url is required")

    article = models.Article(
        url=url,
        deck_id=payload.deck_id,
        status="saved",
        favicon="",
    )
    db.add(article)
    db.commit()
    db.refresh(article)

    # Fetch + extract inline (small enough for MVP; could be a background task).
    extracted = fetch_article(url)
    article.title = extracted.title or article.title or _hostname(url)
    article.author = extracted.author
    article.byline = extracted.byline
    article.content_text = extracted.text
    article.content_html = extracted.html
    article.excerpt = extracted.excerpt
    article.word_count = extracted.word_count
    from app.readability import favicon_for
    article.favicon = favicon_for(url)

    if extracted.error:
        article.status = "error"
        article.error = extracted.error
    else:
        article.status = "fetched"
        article.error = ""

    db.commit()
    db.refresh(article)

    # Auto-generate flashcards if requested, content exists, and AI is configured.
    if payload.generate_cards and not article.cards_generated and extracted.text:
        live_settings = build_settings(db)
        cards = generate_cards(
            extracted.text, live_settings, max_cards=8, title=article.title
        )
        for c in cards:
            db.add(models.Flashcard(
                article_id=article.id,
                deck_id=payload.deck_id,
                front=c.front,
                back=c.back,
                source="ai",
            ))
        if cards:
            article.cards_generated = True
            db.commit()
            db.refresh(article)

    return _article_to_out(article, db)


@router.get("", response_model=list[schemas.ArticleOut])
def list_articles(
    archived: bool = Query(False),
    deck_id: int | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    db: Session = Depends(get_db),
):
    q = db.query(models.Article)
    if not archived:
        q = q.filter(models.Article.archived == False)  # noqa: E712
    if deck_id is not None:
        q = q.filter(models.Article.deck_id == deck_id)
    rows = q.order_by(desc(models.Article.created_at)).offset(offset).limit(limit).all()
    return [_article_to_out(a, db) for a in rows]


@router.get("/{article_id}", response_model=schemas.ArticleDetail)
def get_article(article_id: int, db: Session = Depends(get_db)):
    article = db.get(models.Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")
    base = _article_to_out(article, db)
    return schemas.ArticleDetail(
        **base.model_dump(),
        content_html=article.content_html,
        content_text=article.content_text,
    )


@router.patch("/{article_id}", response_model=schemas.ArticleOut)
def update_article(
    article_id: int, payload: schemas.ArticleUpdate, db: Session = Depends(get_db)
):
    article = db.get(models.Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")
    for field in ("deck_id", "archived", "title"):
        val = getattr(payload, field)
        if val is not None:
            setattr(article, field, val)
    db.commit()
    db.refresh(article)
    return _article_to_out(article, db)


@router.delete("/{article_id}", status_code=204)
def delete_article(article_id: int, db: Session = Depends(get_db)):
    article = db.get(models.Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")
    db.delete(article)
    db.commit()


@router.post("/{article_id}/generate", response_model=list[schemas.FlashcardOut])
def generate_article_cards(
    article_id: int,
    payload: schemas.GenerateRequest,
    db: Session = Depends(get_db),
):
    """(Re)generate flashcards for an article from its extracted text."""
    article = db.get(models.Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")
    if not article.content_text:
        raise HTTPException(400, "Article has no extracted content to generate from.")

    live_settings = build_settings(db)
    cards = generate_cards(
        article.content_text, live_settings, max_cards=payload.max_cards, title=article.title
    )
    created = []
    for c in cards:
        fc = models.Flashcard(
            article_id=article.id,
            deck_id=article.deck_id,
            front=c.front,
            back=c.back,
            source="ai",
        )
        db.add(fc)
        db.commit()
        db.refresh(fc)
        created.append(schemas.FlashcardOut.model_validate(fc))
    if created:
        article.cards_generated = True
        db.commit()
    return created


def _hostname(url: str) -> str:
    from urllib.parse import urlparse
    try:
        return urlparse(url).netloc.replace("www.", "")
    except Exception:
        return url