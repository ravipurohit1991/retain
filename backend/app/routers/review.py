"""Review router — fetch due cards and submit review quality (SM-2)."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.sm2 import schedule

router = APIRouter(prefix="/review", tags=["review"])


@router.get("/due", response_model=list[schemas.FlashcardOut])
def due_cards(
    deck_id: int | None = Query(None),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    q = db.query(models.Flashcard).filter(
        models.Flashcard.suspended == False,  # noqa: E712
        models.Flashcard.due <= now,
    )
    if deck_id is not None:
        q = q.filter(models.Flashcard.deck_id == deck_id)
    return q.order_by(models.Flashcard.due.asc()).limit(limit).all()


@router.get("/next", response_model=schemas.FlashcardOut | None)
def next_due_card(deck_id: int | None = Query(None), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    q = db.query(models.Flashcard).filter(
        models.Flashcard.suspended == False,  # noqa: E712
        models.Flashcard.due <= now,
    )
    if deck_id is not None:
        q = q.filter(models.Flashcard.deck_id == deck_id)
    return q.order_by(models.Flashcard.due.asc()).first()


@router.post("/{card_id}", response_model=schemas.ReviewResult)
def submit_review(
    card_id: int, payload: schemas.ReviewSubmit, db: Session = Depends(get_db)
):
    fc = db.get(models.Flashcard, card_id)
    if not fc:
        raise HTTPException(404, "Flashcard not found")

    now = datetime.now(timezone.utc)
    result = schedule(
        quality=payload.quality,
        ease=fc.ease,
        interval_days=fc.interval_days,
        repetitions=fc.repetitions,
        now=now,
    )

    fc.ease = result.ease
    fc.interval_days = result.interval_days
    fc.repetitions = result.repetitions
    fc.due = result.due
    fc.last_reviewed = now

    db.add(models.ReviewLog(
        flashcard_id=fc.id,
        quality=payload.quality,
        reviewed_at=now,
        interval_after=result.interval_days,
        ease_after=result.ease,
    ))
    db.commit()
    db.refresh(fc)

    return schemas.ReviewResult(
        card=schemas.FlashcardOut.model_validate(fc),
        interval_days=result.interval_days,
        ease=result.ease,
        next_due=result.due,
    )