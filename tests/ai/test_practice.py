"""Practice days, the Streak calculation and the Streak endpoint (learning plan L13).

A Streak counts ISO weeks with 3+ Practice days.
"""

from datetime import UTC, date, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from hypothesis import given
from hypothesis import strategies as st
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import Language, PatternCode
from src.ai.drafts import DraftService
from src.ai.models import Draft, PracticeDay
from src.ai.practice import DAYS_NEEDED, compute_streak
from src.ai.schema import Analysis, Card
from src.ai.service import AnalyzerResult
from src.auth.models import User
from src.auth.security import create_tokens


def analysis(*quotes: str) -> AnalyzerResult:
    analysis = Analysis(
        cards=[
            Card(
                quote=q,
                pattern_code=PatternCode.WO_V2,
                explanation="The finite verb has a fixed position.",
                correction=f"{q} (fixed)",
            )
            for q in quotes
        ],
        confirmed_hypotheses=[],
    )
    return AnalyzerResult(analysis)


def auth(user: User) -> dict[str, str]:
    access_token, _ = create_tokens(subject=user.id)
    return {"Authorization": f"Bearer {access_token}"}


async def practice_days(db: AsyncSession, user: User) -> list[tuple[date, str]]:
    rows = await db.execute(
        select(PracticeDay.day, PracticeDay.language)
        .where(PracticeDay.user_id == user.id)
        .order_by(PracticeDay.day, PracticeDay.language)
        .execution_options(populate_existing=True)
    )
    return [(day, str(language)) for day, language in rows.all()]


def today() -> date:
    return datetime.now(UTC).date()


@pytest.mark.asyncio
class TestRecording:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_first_submission_with_cards_is_not_a_practice_day(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis("a")
        await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe heute ins Kino."},
            headers=auth(verified_user),
        )

        assert await practice_days(db_session, verified_user) == []

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_clean_first_submission_completes_the_draft_and_counts(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis()
        await client.post(
            "/ai/drafts",
            json={"text": "Je suis là.", "language": "fr"},
            headers=auth(verified_user),
        )

        assert await practice_days(db_session, verified_user) == [(today(), "fr")]

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_revisions_on_one_day_are_one_practice_day(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.side_effect = [analysis("a", "b"), analysis("a"), analysis()]
        created = await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe heute nicht ins Kino.", "language": "de"},
            headers=auth(verified_user),
        )
        for text in ("Ich gehe heute ins Kino.", "Ich gehe heute nicht ins Kino."):
            revised = await client.post(
                f"/ai/drafts/{created.json()['draft_id']}/submissions",
                json={"text": text},
                headers=auth(verified_user),
            )
            assert revised.status_code == 201

        assert await practice_days(db_session, verified_user) == [(today(), "de")]

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_each_language_practised_on_a_day_is_kept(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis()
        texts = {"fr": "Je suis à la maison.", "de": "Ich bin zu Hause."}
        for language, text in texts.items():
            await client.post(
                "/ai/drafts",
                json={"text": text, "language": language},
                headers=auth(verified_user),
            )

        assert await practice_days(db_session, verified_user) == [
            (today(), "de"),
            (today(), "fr"),
        ]

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_rejected_revision_or_a_reveal_records_nothing(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis("a")
        created = (
            await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )
        ).json()
        reveal = await client.post(
            f"/ai/drafts/{created['draft_id']}/cards/{created['cards'][0]['id']}/correction",
            headers=auth(verified_user),
        )
        assert reveal.status_code == 200

        draft = await db_session.get(Draft, created["draft_id"])
        assert draft is not None
        draft.completed_at = datetime.now(UTC)
        await db_session.commit()
        rejected = await client.post(
            f"/ai/drafts/{created['draft_id']}/submissions",
            json={"text": "Ich gehe morgen ins Kino."},
            headers=auth(verified_user),
        )
        assert rejected.status_code == 409

        assert await practice_days(db_session, verified_user) == []


@pytest.mark.asyncio
class TestRetention:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_purge_leaves_practice_days(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis()
        created = (
            await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )
        ).json()
        draft = await db_session.get(Draft, created["draft_id"])
        assert draft is not None
        draft.last_submitted_at = datetime.now(UTC) - timedelta(days=31)
        await db_session.commit()

        purged = await DraftService.purge_expired(db_session, retention_days=30)

        assert purged.drafts == 1
        assert len(await practice_days(db_session, verified_user)) == 1

    async def test_deleting_the_user_deletes_their_practice_days(
        self, db_session: AsyncSession, verified_user: User
    ):
        db_session.add(
            PracticeDay(user_id=verified_user.id, day=today(), language=Language.FR)
        )
        await db_session.commit()

        await db_session.execute(delete(User).where(User.id == verified_user.id))
        await db_session.commit()

        assert await practice_days(db_session, verified_user) == []


@pytest.mark.asyncio
class TestStreakEndpoint:
    async def test_requires_authentication(self, client: AsyncClient):
        response = await client.get("/ai/streak")
        assert response.status_code == 401

    async def test_new_learner_has_no_streak(
        self, client: AsyncClient, verified_user: User
    ):
        response = await client.get("/ai/streak", headers=auth(verified_user))

        assert response.status_code == 200
        assert response.json() == {
            "streak_weeks": 0,
            "practice_days_this_week": 0,
            "days_needed": 3,
        }

    async def test_counts_last_week_and_this_week_across_languages(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        monday = today() - timedelta(days=today().weekday())
        last_week = [monday - timedelta(days=7 - d) for d in (0, 2, 4)]
        rows = [(d, Language.FR) for d in last_week]
        rows += [(monday, Language.FR), (monday, Language.DE)]
        db_session.add_all(
            PracticeDay(user_id=verified_user.id, day=d, language=lang)
            for d, lang in rows
        )
        other = User(
            email="other@example.com",
            username="other",
            hashed_password="x",
            is_verified=True,
        )
        db_session.add(other)
        await db_session.flush()
        db_session.add_all(
            PracticeDay(
                user_id=other.id, day=d - timedelta(days=7), language=Language.FR
            )
            for d in last_week
        )
        await db_session.commit()

        response = await client.get("/ai/streak", headers=auth(verified_user))

        assert response.json() == {
            "streak_weeks": 1,
            "practice_days_this_week": 1,
            "days_needed": 3,
        }


TODAY = date(2026, 12, 2)
MONDAY = date(2026, 11, 30)


def week(monday: date, *weekdays: int) -> list[date]:
    """Practice days in the week starting `monday` (0 = Monday)."""
    return [monday + timedelta(days=d) for d in weekdays]


def weeks_ago(n: int) -> date:
    return MONDAY - timedelta(weeks=n)


def test_no_practice_days():
    streak = compute_streak([], TODAY)
    assert (streak.streak_weeks, streak.practice_days_this_week) == (0, 0)
    assert streak.days_needed == DAYS_NEEDED == 3


def test_a_week_with_three_practice_days_counts():
    assert compute_streak(week(weeks_ago(1), 0, 2, 4), TODAY).streak_weeks == 1


def test_a_week_with_two_practice_days_does_not_count():
    assert compute_streak(week(weeks_ago(1), 0, 2), TODAY).streak_weeks == 0


def test_the_week_in_progress_cannot_break_the_streak():
    days = [*week(weeks_ago(2), 0, 1, 2), *week(weeks_ago(1), 3, 4, 5), MONDAY]

    streak = compute_streak(days, TODAY)

    assert streak.streak_weeks == 2
    assert streak.practice_days_this_week == 1


def test_the_week_in_progress_adds_one_once_it_qualifies():
    days = [*week(weeks_ago(1), 0, 1, 2), *week(MONDAY, 0, 1, 2)]

    streak = compute_streak(days, TODAY)

    assert streak.streak_weeks == 2
    assert streak.practice_days_this_week == 3


def test_this_week_alone_is_a_streak_of_one():
    assert compute_streak(week(MONDAY, 0, 1, 2), TODAY).streak_weeks == 1


def test_a_missed_week_breaks_the_streak():
    days = [*week(weeks_ago(3), 0, 1, 2), *week(weeks_ago(1), 0, 1, 2)]
    assert compute_streak(days, TODAY).streak_weeks == 1


def test_last_week_missed_means_no_streak_whatever_came_before():
    days = [*week(weeks_ago(3), 0, 1, 2), *week(weeks_ago(2), 0, 1, 2)]
    assert compute_streak(days, TODAY).streak_weeks == 0


def test_a_day_practised_in_two_languages_is_one_practice_day():
    days = [MONDAY, MONDAY, MONDAY + timedelta(days=1)]
    assert compute_streak(days, TODAY).practice_days_this_week == 2


def test_an_iso_week_that_spans_new_year_is_one_week():
    days = [date(2026, 12, 29), date(2026, 12, 31), date(2027, 1, 2)]
    assert compute_streak(days, date(2027, 1, 6)).streak_weeks == 1


def test_the_streak_runs_across_the_year_boundary():
    days = [
        *week(date(2026, 12, 21), 0, 1, 2),
        *week(date(2026, 12, 28), 1, 3, 5),
        *week(date(2027, 1, 4), 0, 1, 2),
    ]
    streak = compute_streak(days, date(2027, 1, 6))
    assert streak.streak_weeks == 3
    assert streak.practice_days_this_week == 3


def test_sunday_and_the_next_monday_are_different_weeks():
    days = [date(2026, 11, 27), date(2026, 11, 28), date(2026, 11, 29)]
    assert compute_streak(days, MONDAY).streak_weeks == 1
    assert compute_streak(days, MONDAY).practice_days_this_week == 0


_days = st.lists(st.dates(date(2025, 6, 1), TODAY), max_size=40)
_this_week = st.lists(st.dates(MONDAY, TODAY), max_size=3)


class TestStreakProperties:
    @given(days=_days, more=_this_week)
    def test_practising_this_week_never_lowers_the_streak(
        self, days: list[date], more: list[date]
    ):
        before = compute_streak(days, TODAY).streak_weeks
        assert compute_streak(days + more, TODAY).streak_weeks >= before

    @given(days=_days)
    def test_order_and_repeats_do_not_matter(self, days: list[date]):
        assert compute_streak(days * 2, TODAY) == compute_streak(
            sorted(days, reverse=True), TODAY
        )

    @given(days=_days)
    def test_the_streak_never_exceeds_the_qualifying_weeks(self, days: list[date]):
        weeks = {d.isocalendar()[:2] for d in days}
        qualifying = [
            w for w in weeks if sum(d.isocalendar()[:2] == w for d in set(days)) >= 3
        ]
        assert compute_streak(days, TODAY).streak_weeks <= len(qualifying)
