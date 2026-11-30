"""Server-owned Draft history and Repair accounting (ADR 0001)."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy import String, Text, delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import ANALYZER_VERSION, CEFRLevel, Language, PatternCode
from src.ai.drafts import DraftService, compute_repair_credits, count_forfeits
from src.ai.models import Draft, DraftCard, FirstSubmissionStats, WritingTask
from src.ai.schema import Analysis, Card
from src.ai.service import AIService
from src.auth.models import User, UserErrorLedger
from src.auth.security import create_tokens, hash_password

V2 = PatternCode.WO_V2
PREP = PatternCode.KAS_PREP


def card(quote: str, code: PatternCode = V2) -> Card:
    return Card(
        quote=quote,
        pattern_code=code,
        explanation="The finite verb has a fixed position.",
        correction=f"{quote} (fixed)",
    )


def analysis(*cards: Card) -> Analysis:
    return Analysis(cards=list(cards), confirmed_hypotheses=[])


def auth(user: User) -> dict[str, str]:
    access_token, _ = create_tokens(subject=user.id)
    return {"Authorization": f"Bearer {access_token}"}


async def ledger(db: AsyncSession, user: User) -> dict[str, int]:
    rows = await db.scalars(
        select(UserErrorLedger)
        .where(UserErrorLedger.user_id == user.id)
        .execution_options(populate_existing=True)
    )
    return {row.pattern_code: row.error_count for row in rows}


# -- The credit formula --------------------------------------------------------


class TestComputeRepairCredits:
    def test_fixing_one_of_two_errors_earns_one_repair(self):
        assert compute_repair_credits({"WO-V2": 2}, {"WO-V2": 1}, {}) == {"WO-V2": 1}

    def test_reintroduced_error_takes_its_credit_back(self):
        assert compute_repair_credits({"WO-V2": 2}, {"WO-V2": 2}, {}) == {}

    def test_forfeit_cancels_a_repair(self):
        assert compute_repair_credits({"WO-V2": 2}, {}, {"WO-V2": 1}) == {"WO-V2": 1}

    def test_forfeits_are_capped_and_never_go_negative(self):
        assert compute_repair_credits({"WO-V2": 1}, {}, {"WO-V2": 5}) == {}

    def test_errors_new_in_a_revision_earn_nothing(self):
        assert compute_repair_credits({"WO-V2": 1}, {"KAS-PREP": 1}, {}) == {"WO-V2": 1}

    def test_more_errors_than_the_first_submission_clamps_at_zero(self):
        assert compute_repair_credits({"WO-V2": 1}, {"WO-V2": 3}, {}) == {}


class TestCountForfeits:
    VF = "WO-VF"

    def test_requoted_error_is_still_present(self):
        # Seen against the real LLM: the same Error, quoted with a shorter span.
        revealed = [(self.VF, "weil ich habe keine Zeit")]
        latest = [(self.VF, "ich habe keine Zeit")]
        assert count_forfeits(revealed, latest) == {}

    def test_containment_needs_the_same_pattern(self):
        revealed = [(self.VF, "weil ich habe keine Zeit")]
        latest = [("WO-V2", "ich habe keine Zeit")]
        assert count_forfeits(revealed, latest) == {self.VF: 1}

    def test_unrelated_quote_is_a_forfeit(self):
        revealed = [(self.VF, "weil ich habe keine Zeit")]
        latest = [(self.VF, "dass er kommt nicht")]
        assert count_forfeits(revealed, latest) == {self.VF: 1}

    def test_one_error_revealed_in_two_submissions_is_one_forfeit(self):
        revealed = [
            (self.VF, "weil ich habe keine Zeit"),
            (self.VF, "ich habe keine Zeit"),
        ]
        assert count_forfeits(revealed, []) == {self.VF: 1}


# -- The API ---------------------------------------------------------------------


@pytest.mark.asyncio
class TestDraftLifecycle:
    async def test_create_requires_authentication(self, client: AsyncClient):
        response = await client.post("/ai/drafts", json={"text": "Ich gehe."})
        assert response.status_code == 401

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_first_submission_records_errors_and_hides_corrections(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(
            card("Gestern ich habe"), card("Morgen ich gehe"), card("zu den", PREP)
        )

        response = await client.post(
            "/ai/drafts",
            json={
                "text": "Gestern ich habe gelesen. Morgen ich gehe zu den Park.",
                "target_level": "B2",
            },
            headers=auth(verified_user),
        )

        assert response.status_code == 201
        data = response.json()
        assert data["submission_number"] == 1
        assert data["completed"] is False
        assert [c["sentence_index"] for c in data["cards"]] == [0, 1, 1]
        assert all("correction" not in c for c in data["cards"])
        assert mock_analyze.call_args.kwargs["cefr_level"] == CEFRLevel.B2
        assert (
            mock_analyze.call_args.kwargs["language"] == verified_user.target_language
        )
        assert await ledger(db_session, verified_user) == {"WO-V2": 2, "KAS-PREP": 1}

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_clean_first_submission_completes_the_draft(
        self, mock_analyze: AsyncMock, client: AsyncClient, verified_user: User
    ):
        mock_analyze.return_value = analysis()
        created = await client.post(
            "/ai/drafts", json={"text": "Ich gehe."}, headers=auth(verified_user)
        )
        assert created.json()["completed"] is True

        revised = await client.post(
            f"/ai/drafts/{created.json()['draft_id']}/submissions",
            json={"text": "Ich gehe heute."},
            headers=auth(verified_user),
        )
        assert revised.status_code == 409

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_revision_inherits_language_and_level(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        verified_user: User,
    ):
        mock_analyze.side_effect = [analysis(card("a")), analysis()]
        created = await client.post(
            "/ai/drafts",
            json={"text": "a", "language": "fr", "target_level": "B1"},
            headers=auth(verified_user),
        )
        await client.post(
            f"/ai/drafts/{created.json()['draft_id']}/submissions",
            json={"text": "b"},
            headers=auth(verified_user),
        )
        assert mock_analyze.call_args.kwargs == {
            "cefr_level": CEFRLevel.B1,
            "language": Language.FR,
        }


@pytest.mark.asyncio
class TestRepairs:
    async def _create(self, client: AsyncClient, user: User) -> dict:
        response = await client.post(
            "/ai/drafts", json={"text": "draft"}, headers=auth(user)
        )
        assert response.status_code == 201
        return response.json()

    async def _revise(self, client: AsyncClient, user: User, draft_id: int) -> dict:
        response = await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "revision"},
            headers=auth(user),
        )
        assert response.status_code == 201
        return response.json()

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_repairs_count_per_error_and_follow_the_latest_submission(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.side_effect = [
            analysis(card("a"), card("b"), card("x", PREP)),
            analysis(card("b")),  # fixes one V2 and the PREP error
            analysis(card("a"), card("b")),  # breaks V2 again
        ]
        draft = await self._create(client, verified_user)
        assert await ledger(db_session, verified_user) == {"WO-V2": 2, "KAS-PREP": 1}

        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"WO-V2": 1}

        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"WO-V2": 2}

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_errors_new_in_a_revision_are_not_recorded_or_repairable(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        # An unrelated, older KAS-PREP Error from another Draft.
        await AIService.record_user_error(db_session, verified_user.id, [PREP])
        await db_session.commit()
        mock_analyze.side_effect = [
            analysis(card("a")),
            analysis(card("x", PREP)),  # fixes V2, introduces PREP
            analysis(),  # fixes the PREP it introduced
        ]
        draft = await self._create(client, verified_user)
        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"KAS-PREP": 1}

        done = await self._revise(client, verified_user, draft["draft_id"])
        assert done["completed"] is True
        # The older PREP Error is untouched: fixing a self-introduced Error
        # earns nothing (the bug in the old client-claimed scheme).
        assert await ledger(db_session, verified_user) == {"KAS-PREP": 1}

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_revealing_a_still_present_error_forfeits_nothing_until_fixed(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.side_effect = [
            analysis(card("a"), card("b")),
            analysis(card("a")),  # b fixed unaided; a was revealed but remains
            analysis(),  # a fixed after its Correction was revealed
        ]
        draft = await self._create(client, verified_user)
        card_a = draft["cards"][0]

        revealed = await client.post(
            f"/ai/drafts/{draft['draft_id']}/cards/{card_a['id']}/correction",
            headers=auth(verified_user),
        )
        assert revealed.status_code == 200
        assert revealed.json()["correction"] == "a (fixed)"

        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"WO-V2": 1}

        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"WO-V2": 1}

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_requoted_revealed_error_does_not_forfeit_early(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        vf = PatternCode.WO_VF
        mock_analyze.side_effect = [
            analysis(
                card("weil ich habe keine Zeit", vf), card("dass er kommt nicht", vf)
            ),
            # The second Error is fixed unaided; the revealed one remains but
            # the LLM quotes it with a shorter span.
            analysis(card("ich habe keine Zeit", vf)),
        ]
        draft = await self._create(client, verified_user)
        await client.post(
            f"/ai/drafts/{draft['draft_id']}/cards/{draft['cards'][0]['id']}/correction",
            headers=auth(verified_user),
        )

        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"WO-VF": 1}


@pytest.mark.asyncio
class TestAccess:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_only_cards_of_the_latest_submission_can_be_revealed(
        self, mock_analyze: AsyncMock, client: AsyncClient, verified_user: User
    ):
        mock_analyze.side_effect = [analysis(card("a")), analysis(card("a"))]
        created = (
            await client.post(
                "/ai/drafts", json={"text": "a"}, headers=auth(verified_user)
            )
        ).json()
        draft_id = created["draft_id"]
        await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "a"},
            headers=auth(verified_user),
        )

        old = await client.post(
            f"/ai/drafts/{draft_id}/cards/{created['cards'][0]['id']}/correction",
            headers=auth(verified_user),
        )
        assert old.status_code == 409

        missing = await client.post(
            f"/ai/drafts/{draft_id}/cards/999999/correction",
            headers=auth(verified_user),
        )
        assert missing.status_code == 404

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_another_learners_draft_is_not_found(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(card("a"))
        created = (
            await client.post(
                "/ai/drafts", json={"text": "a"}, headers=auth(verified_user)
            )
        ).json()

        other = User(
            email="other@example.com",
            username="other",
            hashed_password=hash_password("Password123!"),
            is_verified=True,
        )
        db_session.add(other)
        await db_session.commit()

        draft_id = created["draft_id"]
        card_id = created["cards"][0]["id"]
        revise = await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "a"},
            headers=auth(other),
        )
        reveal = await client.post(
            f"/ai/drafts/{draft_id}/cards/{card_id}/correction", headers=auth(other)
        )
        assert revise.status_code == 404
        assert reveal.status_code == 404


@pytest.mark.asyncio
class TestRetention:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_purge_deletes_expired_drafts_with_their_cards(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(card("a"))
        old = (
            await client.post(
                "/ai/drafts", json={"text": "a"}, headers=auth(verified_user)
            )
        ).json()
        recent = (
            await client.post(
                "/ai/drafts", json={"text": "b"}, headers=auth(verified_user)
            )
        ).json()

        expired = await db_session.get(Draft, old["draft_id"])
        assert expired is not None
        expired.last_submitted_at = datetime.now(UTC) - timedelta(days=31)
        await db_session.commit()

        purged = await DraftService.purge_expired(db_session, retention_days=30)
        assert purged.drafts == 1

        remaining = (
            await db_session.scalars(
                select(Draft.id).execution_options(populate_existing=True)
            )
        ).all()
        assert remaining == [recent["draft_id"]]
        # Selected rather than `get`, which would answer from the identity map.
        orphan = await db_session.scalar(
            select(DraftCard).where(DraftCard.id == old["cards"][0]["id"])
        )
        assert orphan is None

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_purge_leaves_first_submission_stats(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(card("a"))
        created = (
            await client.post(
                "/ai/drafts", json={"text": "a"}, headers=auth(verified_user)
            )
        ).json()
        expired = await db_session.get(Draft, created["draft_id"])
        assert expired is not None
        expired.last_submitted_at = datetime.now(UTC) - timedelta(days=31)
        await db_session.commit()

        purged = await DraftService.purge_expired(db_session, retention_days=30)

        assert purged.drafts == 1
        assert len(await stats(db_session, verified_user)) == 1


# -- Carryover: first_submission_stats (ADR 0002, learning plan L5, L6) ----------


async def stats(db: AsyncSession, user: User) -> list[FirstSubmissionStats]:
    rows = await db.scalars(
        select(FirstSubmissionStats)
        .where(FirstSubmissionStats.user_id == user.id)
        .order_by(FirstSubmissionStats.id)
        .execution_options(populate_existing=True)
    )
    return list(rows)


@pytest.mark.asyncio
class TestFirstSubmissionStats:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_first_submission_records_one_row_without_text(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(
            card("Gestern ich habe"), card("Morgen ich gehe"), card("zu den", PREP)
        )
        response = await client.post(
            "/ai/drafts",
            json={
                "text": "Gestern ich habe gelesen. Morgen ich gehe zu den Park.",
                "language": "de",
                "target_level": "B1",
            },
            headers=auth(verified_user),
        )
        assert response.status_code == 201

        (row,) = await stats(db_session, verified_user)
        assert row.language == Language.DE
        assert row.cefr_level == CEFRLevel.B1
        assert row.word_count == 10
        assert row.error_counts == {"WO-V2": 2, "KAS-PREP": 1}
        assert row.analyzer_version == ANALYZER_VERSION
        assert row.answers_writing_task is False
        assert row.submitted_at is not None
        # Only ids, codes, counts and the version: never a string of the Draft.
        text_columns = [
            c.name
            for c in FirstSubmissionStats.__table__.columns
            if isinstance(c.type, String | Text)
        ]
        assert text_columns == ["language", "cefr_level"]

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_clean_first_submission_still_records_a_row(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis()
        await client.post(
            "/ai/drafts", json={"text": "Ich gehe."}, headers=auth(verified_user)
        )

        (row,) = await stats(db_session, verified_user)
        assert row.error_counts == {}
        assert row.word_count == 2

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_revisions_record_nothing(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.side_effect = [analysis(card("a")), analysis(card("a"))]
        created = await client.post(
            "/ai/drafts", json={"text": "a"}, headers=auth(verified_user)
        )
        revised = await client.post(
            f"/ai/drafts/{created.json()['draft_id']}/submissions",
            json={"text": "a b"},
            headers=auth(verified_user),
        )
        assert revised.status_code == 201

        assert len(await stats(db_session, verified_user)) == 1

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_records_whether_the_draft_answers_a_writing_task(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis()
        task = WritingTask(
            user_id=verified_user.id,
            language=Language.FR,
            cefr_level=CEFRLevel.A2,
            scenario="Describe your weekend.",
            target_patterns=[PatternCode.FR_NEG],
        )
        db_session.add(task)
        await db_session.commit()

        response = await client.post(
            "/ai/drafts",
            json={
                "text": "Je ne suis pas allé.",
                "language": "fr",
                "target_level": "A2",
                "writing_task_id": task.id,
            },
            headers=auth(verified_user),
        )
        assert response.status_code == 201

        (row,) = await stats(db_session, verified_user)
        assert row.answers_writing_task is True

    @patch("src.ai.service.graph")
    async def test_a_cache_hit_still_records_a_row(
        self,
        mock_graph: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "analysis": analysis(card("zu den", PREP)),
                "is_valid": True,
                "iterations": 1,
            }
        )
        for _ in range(2):
            response = await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe zu den Bahnhof."},
                headers=auth(verified_user),
            )
            assert response.status_code == 201

        assert mock_graph.ainvoke.call_count == 1  # the second was a cache hit
        rows = await stats(db_session, verified_user)
        assert [row.error_counts for row in rows] == [{"KAS-PREP": 1}] * 2

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_deleting_the_user_deletes_their_rows(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(card("a"))
        await client.post("/ai/drafts", json={"text": "a"}, headers=auth(verified_user))
        assert len(await stats(db_session, verified_user)) == 1

        await db_session.execute(delete(User).where(User.id == verified_user.id))
        await db_session.commit()

        assert await stats(db_session, verified_user) == []
