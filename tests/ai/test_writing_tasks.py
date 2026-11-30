"""Stored Writing Tasks and the Draft → Writing Task link (storage only)."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai import schema
from src.ai.constants import CEFRLevel, Language, PatternCode
from src.ai.drafts import DraftService
from src.ai.models import Draft, WritingTask
from src.ai.schema import Analysis
from src.auth.models import User
from src.auth.security import create_tokens, hash_password


def auth(user: User) -> dict[str, str]:
    access_token, _ = create_tokens(subject=user.id)
    return {"Authorization": f"Bearer {access_token}"}


async def stored_task(
    db: AsyncSession,
    user: User,
    language: Language = Language.DE,
    cefr_level: CEFRLevel = CEFRLevel.B1,
) -> WritingTask:
    task = WritingTask(
        user_id=user.id,
        language=language,
        cefr_level=cefr_level,
        scenario="Explain to a detective why you were at the station.",
        target_patterns=[PatternCode.WO_VF],
    )
    db.add(task)
    await db.commit()
    return task


async def other_user(db: AsyncSession) -> User:
    other = User(
        email="other@example.com",
        username="other",
        hashed_password=hash_password("Password123!"),
        is_verified=True,
    )
    db.add(other)
    await db.commit()
    return other


async def draft_task_ids(db: AsyncSession) -> list[int | None]:
    rows = await db.scalars(
        select(Draft.writing_task_id)
        .order_by(Draft.id)
        .execution_options(populate_existing=True)
    )
    return list(rows.all())


@pytest.mark.asyncio
class TestGenerateWritingTask:
    @patch("src.ai.service.structured_writing_task_llm")
    async def test_generating_a_task_stores_it(
        self,
        mock_llm: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_llm.ainvoke = AsyncMock(
            return_value=schema.WritingTask(
                scenario="Tell a detective why you went to the station at 3 AM.",
                target_patterns=[PatternCode.KAS_PREP],
            )
        )

        response = await client.post(
            "/ai/writing-tasks",
            json={"target_level": "A2", "language": "de"},
            headers=auth(verified_user),
        )

        assert response.status_code == 201
        data = response.json()
        assert data["target_patterns"] == ["KAS-PREP"]
        assert data["language"] == "de"
        assert data["cefr_level"] == "A2"

        task = await db_session.scalar(
            select(WritingTask)
            .where(WritingTask.id == data["id"])
            .execution_options(populate_existing=True)
        )
        assert task is not None
        assert task.user_id == verified_user.id
        assert task.scenario == data["scenario"]
        assert task.target_patterns == ["KAS-PREP"]

    async def test_generating_a_task_requires_authentication(self, client: AsyncClient):
        response = await client.post("/ai/writing-tasks", json={})
        assert response.status_code == 401


@pytest.mark.asyncio
class TestDraftLink:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_drafts_answering_a_task_store_the_link(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = Analysis(cards=[], confirmed_hypotheses=[])
        task = await stored_task(db_session, verified_user)
        body = {
            "text": "Ich gehe.",
            "language": "de",
            "target_level": "B1",
            "writing_task_id": task.id,
        }

        # A restart is another Draft answering the same task.
        for _ in range(2):
            response = await client.post(
                "/ai/drafts", json=body, headers=auth(verified_user)
            )
            assert response.status_code == 201
        free = await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe."},
            headers=auth(verified_user),
        )
        assert free.status_code == 201

        assert await draft_task_ids(db_session) == [task.id, task.id, None]

    @pytest.mark.parametrize(
        ("language", "target_level", "status"),
        [
            ("de", "B1", 404),  # another learner's task
            ("fr", "B1", 409),  # language differs
            ("de", "A2", 409),  # CEFR level differs
        ],
    )
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_task_must_be_the_learners_own_and_match_the_draft(
        self,
        mock_analyze: AsyncMock,
        language: str,
        target_level: str,
        status: int,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        owner = await other_user(db_session) if status == 404 else verified_user
        task = await stored_task(db_session, owner)

        response = await client.post(
            "/ai/drafts",
            json={
                "text": "Ich gehe.",
                "language": language,
                "target_level": target_level,
                "writing_task_id": task.id,
            },
            headers=auth(verified_user),
        )

        assert response.status_code == status
        assert response.json()["error"] == "domain_error"
        # Rejected before any LLM call, and no Draft is created.
        mock_analyze.assert_not_called()
        assert await draft_task_ids(db_session) == []

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_missing_task_is_not_found(
        self, mock_analyze: AsyncMock, client: AsyncClient, verified_user: User
    ):
        response = await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe.", "writing_task_id": 999999},
            headers=auth(verified_user),
        )
        assert response.status_code == 404
        mock_analyze.assert_not_called()


@pytest.mark.asyncio
class TestRetention:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_purge_keeps_tasks_only_while_recent_or_answered(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = Analysis(cards=[], confirmed_hypotheses=[])
        long_ago = datetime.now(UTC) - timedelta(days=31)

        recent = await stored_task(db_session, verified_user)
        unanswered = await stored_task(db_session, verified_user)
        answered = await stored_task(db_session, verified_user)
        answered_by_expired = await stored_task(db_session, verified_user)
        for task in (unanswered, answered, answered_by_expired):
            task.created_at = long_ago
        await db_session.commit()

        drafts = []
        for task in (answered, answered_by_expired):
            response = await client.post(
                "/ai/drafts",
                json={
                    "text": "Ich gehe.",
                    "language": "de",
                    "target_level": "B1",
                    "writing_task_id": task.id,
                },
                headers=auth(verified_user),
            )
            drafts.append(response.json()["draft_id"])
        expired = await db_session.get(Draft, drafts[1])
        assert expired is not None
        expired.last_submitted_at = long_ago
        await db_session.commit()

        purged = await DraftService.purge_expired(db_session, retention_days=30)

        assert (purged.drafts, purged.writing_tasks) == (1, 2)
        remaining = await db_session.scalars(
            select(WritingTask.id)
            .order_by(WritingTask.id)
            .execution_options(populate_existing=True)
        )
        assert remaining.all() == [recent.id, answered.id]
