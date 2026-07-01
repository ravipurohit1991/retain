"""Flashcards router — CRUD for cards and decks."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/flashcards", tags=["flashcards"])


@router.get("", response_model=list[schemas.FlashcardOut])
def list_flashcards(
    deck_id: int | None = Query(None),
    article_id: int | None = Query(None),
    suspended: bool | None = Query(None),
    limit: int = Query(200, le=1000),
    db: Session = Depends(get_db),
):
    q = db.query(models.Flashcard)
    if deck_id is not None:
        q = q.filter(models.Flashcard.deck_id == deck_id)
    if article_id is not None:
        q = q.filter(models.Flashcard.article_id == article_id)
    if suspended is not None:
        q = q.filter(models.Flashcard.suspended == suspended)
    return q.order_by(desc(models.Flashcard.created_at)).limit(limit).all()


@router.post("", response_model=schemas.FlashcardOut, status_code=201)
def create_flashcard(payload: schemas.FlashcardCreate, db: Session = Depends(get_db)):
    fc = models.Flashcard(
        front=payload.front,
        back=payload.back,
        deck_id=payload.deck_id,
        article_id=payload.article_id,
        source="manual",
    )
    db.add(fc)
    db.commit()
    db.refresh(fc)
    return fc


@router.patch("/{card_id}", response_model=schemas.FlashcardOut)
def update_flashcard(
    card_id: int, payload: schemas.FlashcardUpdate, db: Session = Depends(get_db)
):
    fc = db.get(models.Flashcard, card_id)
    if not fc:
        raise HTTPException(404, "Flashcard not found")
    for field in ("front", "back", "deck_id", "suspended"):
        val = getattr(payload, field)
        if val is not None:
            setattr(fc, field, val)
    db.commit()
    db.refresh(fc)
    return fc


@router.delete("/{card_id}", status_code=204)
def delete_flashcard(card_id: int, db: Session = Depends(get_db)):
    fc = db.get(models.Flashcard, card_id)
    if not fc:
        raise HTTPException(404, "Flashcard not found")
    db.delete(fc)
    db.commit()


# ---- Decks -----------------------------------------------------------------
decks_router = APIRouter(prefix="/decks", tags=["decks"])


def _deck_to_out(deck: models.Deck, db: Session) -> schemas.DeckOut:
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    card_count = db.query(models.Flashcard).filter(models.Flashcard.deck_id == deck.id).count()
    due_count = db.query(models.Flashcard).filter(
        models.Flashcard.deck_id == deck.id,
        models.Flashcard.suspended == False,  # noqa: E712
        models.Flashcard.due <= now,
    ).count()
    return schemas.DeckOut(
        id=deck.id, name=deck.name, description=deck.description,
        created_at=deck.created_at, card_count=card_count, due_count=due_count,
    )


@decks_router.get("", response_model=list[schemas.DeckOut])
def list_decks(db: Session = Depends(get_db)):
    decks = db.query(models.Deck).order_by(models.Deck.name).all()
    return [_deck_to_out(d, db) for d in decks]


@decks_router.post("", response_model=schemas.DeckOut, status_code=201)
def create_deck(payload: schemas.DeckCreate, db: Session = Depends(get_db)):
    deck = models.Deck(name=payload.name, description=payload.description)
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return _deck_to_out(deck, db)


@decks_router.delete("/{deck_id}", status_code=204)
def delete_deck(deck_id: int, db: Session = Depends(get_db)):
    deck = db.get(models.Deck, deck_id)
    if not deck:
        raise HTTPException(404, "Deck not found")
    db.delete(deck)
    db.commit()