"""Server-owned Draft history and Repair accounting (ADR 0001)."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from hypothesis import given
from hypothesis import strategies as st
from sqlalchemy import String, Text, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import ANALYZER_VERSION, CEFRLevel, Language, PatternCode
from src.ai.drafts import DraftService, compute_repair_credits, count_forfeits
from src.ai.models import (
    Draft,
    DraftCard,
    FirstSubmissionStats,
    PracticeDay,
    Submission,
    WritingTask,
)
from src.ai.schema import Analysis, Card
from src.ai.service import AIService, AnalyzerResult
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


def analysis(*cards: Card) -> AnalyzerResult:
    return AnalyzerResult(Analysis(cards=list(cards), confirmed_hypotheses=[]))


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


_counts = st.dictionaries(
    st.sampled_from(["WO-V2", "WO-VF", "KAS-PREP"]), st.integers(0, 6)
)


class TestRepairCreditProperties:
    @given(first=_counts, latest=_counts, forfeits=_counts)
    def test_credits_never_exceed_what_the_first_submission_recorded(
        self, first: dict[str, int], latest: dict[str, int], forfeits: dict[str, int]
    ):
        credits = compute_repair_credits(first, latest, forfeits)
        assert all(0 < n <= first[code] for code, n in credits.items())

    @given(first=_counts, latest=_counts, forfeits=_counts, extra=_counts)
    def test_more_errors_or_forfeits_never_earn_more(
        self,
        first: dict[str, int],
        latest: dict[str, int],
        forfeits: dict[str, int],
        extra: dict[str, int],
    ):
        def more(counts: dict[str, int]) -> dict[str, int]:
            return {c: counts.get(c, 0) + extra.get(c, 0) for c in counts | extra}

        credits = compute_repair_credits(first, latest, forfeits)
        for worse in (
            compute_repair_credits(first, more(latest), forfeits),
            compute_repair_credits(first, latest, more(forfeits)),
        ):
            assert all(worse.get(c, 0) <= credits.get(c, 0) for c in first)

    @given(first=_counts)
    def test_fixing_everything_unrevealed_repairs_every_error(
        self, first: dict[str, int]
    ):
        expected = {code: n for code, n in first.items() if n}
        assert compute_repair_credits(first, {}, {}) == expected


class TestCountForfeits:
    VF = "WO-VF"

    def test_requoted_error_is_still_present(self):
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


@pytest.mark.asyncio
class TestDraftLifecycle:
    async def test_create_requires_authentication(self, client: AsyncClient):
        response = await client.post(
            "/ai/drafts", json={"text": "Ich gehe nach Hause."}
        )
        assert response.status_code == 401

    @pytest.mark.invariant(1, 5)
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
            "/ai/drafts",
            json={"text": "Ich gehe nach Hause."},
            headers=auth(verified_user),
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
            json={
                "text": "Je suis à la maison.",
                "language": "fr",
                "target_level": "B1",
            },
            headers=auth(verified_user),
        )
        await client.post(
            f"/ai/drafts/{created.json()['draft_id']}/submissions",
            json={"text": "Je suis dans la maison."},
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
            "/ai/drafts", json={"text": "Gestern ich habe gelesen."}, headers=auth(user)
        )
        assert response.status_code == 201
        return response.json()

    async def _revise(self, client: AsyncClient, user: User, draft_id: int) -> dict:
        response = await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "Gestern habe ich gelesen."},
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
            analysis(card("b")),
            analysis(card("a"), card("b")),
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
        await AIService.record_user_error(db_session, verified_user.id, [PREP])
        await db_session.commit()
        mock_analyze.side_effect = [
            analysis(card("a")),
            analysis(card("x", PREP)),
            analysis(),
        ]
        draft = await self._create(client, verified_user)
        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"KAS-PREP": 1}

        done = await self._revise(client, verified_user, draft["draft_id"])
        assert done["completed"] is True
        assert await ledger(db_session, verified_user) == {"KAS-PREP": 1}

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_revision_marks_the_cards_its_previous_submission_lacked(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        verified_user: User,
    ):
        mock_analyze.side_effect = [
            analysis(card("weil ich habe keine Zeit")),
            analysis(card("ich habe keine Zeit"), card("x", PREP)),
            analysis(card("x", PREP)),
        ]
        first = await self._create(client, verified_user)
        assert [c["new_in_revision"] for c in first["cards"]] == [False]

        revision = await self._revise(client, verified_user, first["draft_id"])
        assert [(c["quote"], c["new_in_revision"]) for c in revision["cards"]] == [
            ("ich habe keine Zeit", False),
            ("x", True),
        ]

        again = await self._revise(client, verified_user, first["draft_id"])
        assert [c["new_in_revision"] for c in again["cards"]] == [False]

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
            analysis(card("a")),
            analysis(),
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
            analysis(card("ich habe keine Zeit", vf)),
        ]
        draft = await self._create(client, verified_user)
        await client.post(
            f"/ai/drafts/{draft['draft_id']}/cards/{draft['cards'][0]['id']}/correction",
            headers=auth(verified_user),
        )

        await self._revise(client, verified_user, draft["draft_id"])
        assert await ledger(db_session, verified_user) == {"WO-VF": 1}


class TestConcurrency:
    """The LLM runs without a lock, so a Revision re-checks the Draft under one."""

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_draft_completed_during_the_analysis_takes_no_revision(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(card("Gestern ich habe"))
        created = await client.post(
            "/ai/drafts",
            json={"text": "Gestern ich habe gelesen."},
            headers=auth(verified_user),
        )
        draft_id = created.json()["draft_id"]
        ledger_before = await ledger(db_session, verified_user)

        async def completed_elsewhere(*args, **kwargs) -> AnalyzerResult:
            async with AsyncSession(db_session.bind) as other:
                await other.execute(
                    update(Draft)
                    .where(Draft.id == draft_id)
                    .values(completed_at=datetime.now(UTC))
                )
                await other.commit()
            return analysis()

        mock_analyze.side_effect = completed_elsewhere
        response = await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "Gestern habe ich gelesen."},
            headers=auth(verified_user),
        )

        assert response.status_code == 409
        submissions = await db_session.scalar(
            select(func.count())
            .select_from(Submission)
            .where(Submission.draft_id == draft_id)
        )
        assert submissions == 1
        assert await ledger(db_session, verified_user) == ledger_before
        assert await db_session.scalar(select(func.count(PracticeDay.day))) == 0


@pytest.mark.asyncio
class TestAccess:
    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_only_cards_of_the_latest_submission_can_be_revealed(
        self, mock_analyze: AsyncMock, client: AsyncClient, verified_user: User
    ):
        mock_analyze.side_effect = [analysis(card("a")), analysis(card("a"))]
        created = (
            await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )
        ).json()
        draft_id = created["draft_id"]
        await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "Ich gehe heute ins Kino."},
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
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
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
            json={"text": "Ich gehe heute ins Kino."},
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
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )
        ).json()
        recent = (
            await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe morgen ins Kino."},
                headers=auth(verified_user),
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
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )
        ).json()
        expired = await db_session.get(Draft, created["draft_id"])
        assert expired is not None
        expired.last_submitted_at = datetime.now(UTC) - timedelta(days=31)
        await db_session.commit()

        purged = await DraftService.purge_expired(db_session, retention_days=30)

        assert purged.drafts == 1
        assert len(await stats(db_session, verified_user)) == 1

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_purge_clears_expired_draft_debt_from_error_ledger(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.return_value = analysis(card("a", code=PatternCode.WO_V2))
        old = (
            await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )
        ).json()
        await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe morgen ins Kino."},
            headers=auth(verified_user),
        )
        assert await ledger(db_session, verified_user) == {PatternCode.WO_V2: 2}

        expired = await db_session.get(Draft, old["draft_id"])
        assert expired is not None
        expired.last_submitted_at = datetime.now(UTC) - timedelta(days=31)
        await db_session.commit()

        purged = await DraftService.purge_expired(db_session, retention_days=30)

        assert purged.drafts == 1
        assert await ledger(db_session, verified_user) == {PatternCode.WO_V2: 1}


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
            "/ai/drafts",
            json={"text": "Ich gehe nach Hause."},
            headers=auth(verified_user),
        )

        (row,) = await stats(db_session, verified_user)
        assert row.error_counts == {}
        assert row.word_count == 4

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
            "/ai/drafts",
            json={"text": "Ich gehe heute ins Kino."},
            headers=auth(verified_user),
        )
        revised = await client.post(
            f"/ai/drafts/{created.json()['draft_id']}/submissions",
            json={"text": "Ich gehe heute nicht ins Kino."},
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

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_degraded_analysis_is_marked_on_its_row(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.side_effect = [
            AnalyzerResult(analysis(card("a")).analysis, degraded=True),
            analysis(card("a")),
        ]
        for _ in range(2):
            await client.post(
                "/ai/drafts",
                json={"text": "Ich gehe heute ins Kino."},
                headers=auth(verified_user),
            )

        rows = await stats(db_session, verified_user)
        assert sorted(row.degraded for row in rows) == [False, True]
        assert await ledger(db_session, verified_user) == {"WO-V2": 2}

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
                "analysis": analysis(card("zu den", PREP)).analysis,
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

        assert mock_graph.ainvoke.call_count == 1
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
        await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe heute ins Kino."},
            headers=auth(verified_user),
        )
        assert len(await stats(db_session, verified_user)) == 1

        await db_session.execute(delete(User).where(User.id == verified_user.id))
        await db_session.commit()

        assert await stats(db_session, verified_user) == []


@pytest.mark.invariant(12)
@pytest.mark.asyncio
class TestUnanalysableSubmissions:
    """Learning plan L28: turned away before any LLM call, recording nothing."""

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_first_submission_not_in_the_drafts_language_records_nothing(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        response = await client.post(
            "/ai/drafts",
            json={"text": "I am going to the station because I have no time."},
            headers=auth(verified_user),
        )

        assert response.status_code == 422
        body = response.json()
        assert body["error"] == "domain_error"
        assert body["field"] == "text"
        assert "German" in body["message"]
        mock_analyze.assert_not_called()
        assert await db_session.scalar(select(func.count()).select_from(Draft)) == 0
        assert await stats(db_session, verified_user) == []
        assert await ledger(db_session, verified_user) == {}
        assert (
            await db_session.scalar(select(func.count()).select_from(PracticeDay)) == 0
        )

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_too_short_says_so(
        self, mock_analyze: AsyncMock, client: AsyncClient, verified_user: User
    ):
        response = await client.post(
            "/ai/drafts",
            json={"text": "Bonjour !", "language": "fr"},
            headers=auth(verified_user),
        )

        assert response.status_code == 422
        assert response.json()["field"] == "text"
        assert "too short" in response.json()["message"]
        mock_analyze.assert_not_called()

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_unanalysable_revision_leaves_the_draft_open(
        self,
        mock_analyze: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_analyze.side_effect = [analysis(card("ich habe")), analysis()]
        created = await client.post(
            "/ai/drafts",
            json={"text": "Gestern ich habe gelesen.", "language": "de"},
            headers=auth(verified_user),
        )
        draft_id = created.json()["draft_id"]

        rejected = await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "Hier je mange une pomme verte."},
            headers=auth(verified_user),
        )
        assert rejected.status_code == 422
        assert rejected.json()["field"] == "text"
        assert mock_analyze.call_count == 1
        assert await ledger(db_session, verified_user) == {"WO-V2": 1}

        revised = await client.post(
            f"/ai/drafts/{draft_id}/submissions",
            json={"text": "Gestern habe ich gelesen."},
            headers=auth(verified_user),
        )
        assert revised.status_code == 201
        assert revised.json()["submission_number"] == 2
        assert revised.json()["completed"] is True
