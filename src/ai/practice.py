"""Practice days and the Streak (learning plan L13).

A Practice day is a UTC day on which the learner submitted a Revision or
Completed a Draft. The Streak counts consecutive ISO weeks (Monday to Sunday)
with at least `DAYS_NEEDED` Practice days. The week in progress can add to
the Streak but never break it. Rows have no foreign key to `drafts`, so the
Draft purge (ADR 0001) leaves them alone.
"""

from collections import Counter
from collections.abc import Iterable
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import Language
from src.ai.models import PracticeDay
from src.ai.schema import StreakResponse

DAYS_NEEDED = 3


def _week_of(day: date) -> tuple[int, int]:
    iso = day.isocalendar()
    return iso.year, iso.week


def compute_streak(days: Iterable[date], today: date) -> StreakResponse:
    """The Streak as of `today`, from Practice days in any language."""
    per_week = Counter(_week_of(day) for day in set(days))

    def qualifies(day: date) -> bool:
        return per_week[_week_of(day)] >= DAYS_NEEDED

    # Walk back a week at a time from last week; stepping by dates rather
    # than week numbers handles ISO years with 52 or 53 weeks.
    streak = 0
    week = today - timedelta(weeks=1)
    while qualifies(week):
        streak += 1
        week -= timedelta(weeks=1)
    if qualifies(today):
        streak += 1

    return StreakResponse(
        streak_weeks=streak,
        practice_days_this_week=per_week[_week_of(today)],
        days_needed=DAYS_NEEDED,
    )


class PracticeService:
    @staticmethod
    async def record(
        db: AsyncSession, user_id: int, language: Language, at: datetime
    ) -> None:
        """Mark `at`'s UTC day as a Practice day. The caller commits."""
        await db.execute(
            pg_insert(PracticeDay)
            .values(user_id=user_id, day=at.astimezone(UTC).date(), language=language)
            .on_conflict_do_nothing()
        )

    @staticmethod
    async def streak(db: AsyncSession, user_id: int) -> StreakResponse:
        days = await db.scalars(
            select(PracticeDay.day).where(PracticeDay.user_id == user_id).distinct()
        )
        return compute_streak(days.all(), datetime.now(UTC).date())
