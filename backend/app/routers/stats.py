"""Stats router — dashboard metrics."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("", response_model=schemas.StatsOut)
def get_stats(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    seven_days_ago = now - timedelta(days=7)

    total_cards = db.query(func.count(models.Flashcard.id)).scalar() or 0
    due_cards = db.query(func.count(models.Flashcard.id)).filter(
        models.Flashcard.suspended == False,  # noqa: E712
        models.Flashcard.due <= now,
    ).scalar() or 0
    total_articles = db.query(func.count(models.Article.id)).filter(
        models.Article.archived == False  # noqa: E712
    ).scalar() or 0

    reviews_today = db.query(func.count(models.ReviewLog.id)).filter(
        models.ReviewLog.reviewed_at >= today_start
    ).scalar() or 0
    reviews_7d = db.query(func.count(models.ReviewLog.id)).filter(
        models.ReviewLog.reviewed_at >= seven_days_ago
    ).scalar() or 0

    # Streak: consecutive days (ending today or yesterday) with >=1 review.
    streak_days = _compute_streak(db)

    # Retention rate: share of reviews in last 7d with quality >= 3.
    recent = db.query(models.ReviewLog).filter(
        models.ReviewLog.reviewed_at >= seven_days_ago
    ).all()
    if recent:
        retention_rate = sum(1 for r in recent if r.quality >= 3) / len(recent)
    else:
        retention_rate = 0.0

    # Cards reviewed per day for the last 14 days.
    cards_by_day = []
    for i in range(13, -1, -1):
        day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        count = db.query(func.count(models.ReviewLog.id)).filter(
            models.ReviewLog.reviewed_at >= day_start,
            models.ReviewLog.reviewed_at < day_end,
        ).scalar() or 0
        cards_by_day.append({"date": day_start.date().isoformat(), "count": count})

    return schemas.StatsOut(
        total_cards=total_cards,
        due_cards=due_cards,
        total_articles=total_articles,
        reviews_today=reviews_today,
        reviews_7d=reviews_7d,
        streak_days=streak_days,
        retention_rate=round(retention_rate, 3),
        cards_by_day=cards_by_day,
    )


def _compute_streak(db: Session) -> int:
    """Count consecutive days with >=1 review, ending today or yesterday."""
    now = datetime.now(timezone.utc)
    # Distinct review days, descending.
    rows = db.execute(
        select(func.date(models.ReviewLog.reviewed_at)).distinct()
    ).all()
    days = {r[0] for r in rows}
    streak = 0
    cursor = now.date()
    # Allow the streak to count from yesterday if nothing reviewed yet today.
    if cursor.isoformat() not in days and (cursor - timedelta(days=1)).isoformat() in days:
        cursor = cursor - timedelta(days=1)
    while cursor.isoformat() in days:
        streak += 1
        cursor = cursor - timedelta(days=1)
    return streak