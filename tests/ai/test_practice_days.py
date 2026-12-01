"""Recording Practice days and serving the Streak (learning plan L13)."""

from datetime import UTC, date, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import Language, PatternCode
from src.ai.drafts import DraftService
from src.ai.models import Draft, PracticeDay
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
