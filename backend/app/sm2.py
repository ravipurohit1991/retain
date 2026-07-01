"""SM-2 spaced-repetition algorithm (SuperMemo 2).

Quality scale:
    0 - complete blackout
    1 - incorrect, but felt familiar
    2 - incorrect, but easy to recall once seen
    3 - correct, but with serious difficulty
    4 - correct, after some hesitation
    5 - perfect recall
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class SM2Result:
    ease: float
    interval_days: int
    repetitions: int
    due: datetime


def schedule(
    *,
    quality: int,
    ease: float,
    interval_days: int,
    repetitions: int,
    now: datetime | None = None,
) -> SM2Result:
    """Compute the next SM-2 scheduling state from a review quality."""
    if now is None:
        now = datetime.now(timezone.utc)

    q = max(0, min(5, int(quality)))
    new_ease = ease
    new_reps = repetitions
    new_interval = interval_days

    if q < 3:
        # Failed — reset repetitions, relearn today (+1 day grace).
        new_reps = 0
        new_interval = 1
    else:
        new_reps = repetitions + 1
        if new_reps == 1:
            new_interval = 1
        elif new_reps == 2:
            new_interval = 3
        else:
            new_interval = round(interval_days * ease)

    # Ease factor update (SM-2 formula), floored at 1.3.
    new_ease = ease + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    new_ease = max(1.3, round(new_ease, 4))

    # Cap absurdly long intervals (keeps the deck reachable).
    new_interval = max(1, min(new_interval, 365 * 2))

    due = now + timedelta(days=new_interval)
    return SM2Result(
        ease=new_ease,
        interval_days=new_interval,
        repetitions=new_reps,
        due=due,
    )