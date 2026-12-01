"""Deterministic Weakness ranking, Stabilizing detection, and GET /ai/ledger."""

from datetime import UTC, datetime, timedelta

import pytest
from httpx import AsyncClient
from hypothesis import given, settings
from hypothesis import strategies as st
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import (
    ANALYZER_VERSION,
    TAXONOMY,
    CEFRLevel,
    Language,
    PatternCode,
)
from src.ai.models import (
    Draft,
    DraftCard,
    FirstSubmissionStats,
    Submission,
    WritingTask,
)
from src.ai.schema import PatternStatusKind
from src.ai.weaknesses import (
    LOOKBACK_DAYS,
    SubmissionSnapshot,
    WeaknessService,
    build_ledger_summary,
    score_patterns,
    stabilizing_patterns,
)
from src.auth.models import User
from src.auth.security import create_tokens

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def snap(
    days_ago: float,
    errors: dict[str, int],
    *,
    words: int = 40,
    degraded: bool | None = False,
) -> SubmissionSnapshot:
    return SubmissionSnapshot(
        submitted_at=NOW - timedelta(days=days_ago),
        word_count=words,
        error_counts=errors,
        degraded=degraded,
    )


def auth(user: User) -> dict[str, str]:
    access_token, _ = create_tokens(subject=user.id)
    return {"Authorization": f"Bearer {access_token}"}


class TestScorePatterns:
    def test_recent_errors_outrank_older_errors_and_ignore_expired_window(self):
        submissions = [
            snap(LOOKBACK_DAYS + 5, {PatternCode.WO_V2.value: 5}),
            snap(28, {PatternCode.KAS_PREP.value: 2}),
            snap(1, {PatternCode.ART_GEN.value: 2}),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=Language.DE, now=NOW
        )
        codes = [item.code for item in ranked]
        assert codes == [PatternCode.ART_GEN, PatternCode.KAS_PREP]
        assert PatternCode.WO_V2 not in codes

    def test_recent_error_outranks_older_error_when_both_are_active(self):
        submissions = [
            snap(25, {PatternCode.KAS_PREP.value: 2}),
            snap(1, {PatternCode.ART_GEN.value: 2}),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=Language.DE, now=NOW
        )
        assert [item.code for item in ranked] == [
            PatternCode.ART_GEN,
            PatternCode.KAS_PREP,
        ]

    def test_cross_draft_recurrence_outranks_single_draft_burst(self):
        submissions = [
            snap(3, {PatternCode.KAS_PREP.value: 1}),
            snap(2, {PatternCode.KAS_PREP.value: 1}),
            snap(1, {PatternCode.KAS_PREP.value: 1, PatternCode.KAS_DAT.value: 3}),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=Language.DE, now=NOW
        )
        assert [item.code for item in ranked] == [
            PatternCode.KAS_PREP,
            PatternCode.KAS_DAT,
        ]
        assert ranked[0].drafts_affected == 3
        assert ranked[1].drafts_affected == 1

    def test_l5_reveal_boosts_pattern_priority_with_cap(self):
        submissions = [
            snap(1, {PatternCode.KAS_PREP.value: 1, PatternCode.KAS_DAT.value: 1}),
        ]
        ranked = score_patterns(
            submissions,
            user_cefr=CEFRLevel.B1,
            language=Language.DE,
            now=NOW,
            l5_reveals={PatternCode.KAS_DAT: 1},
        )
        assert [item.code for item in ranked] == [
            PatternCode.KAS_DAT,
            PatternCode.KAS_PREP,
        ]
        assert ranked[0].score == pytest.approx(ranked[1].score * 1.25)

        capped = score_patterns(
            submissions,
            user_cefr=CEFRLevel.B1,
            language=Language.DE,
            now=NOW,
            l5_reveals={PatternCode.KAS_DAT: 10},
        )
        assert capped[0].score == pytest.approx(capped[1].score * 1.5)

    @pytest.mark.invariant(8)
    @pytest.mark.parametrize(
        ("language", "lower_stage", "higher_stage"),
        [
            (Language.DE, PatternCode.WO_KLAM, PatternCode.WO_VF),
            (Language.FR, PatternCode.FR_NEG, PatternCode.FR_REL),
        ],
    )
    def test_lower_broken_processability_stage_is_prioritized(
        self, language: Language, lower_stage: PatternCode, higher_stage: PatternCode
    ):
        submissions = [
            snap(1, {lower_stage.value: 1, higher_stage.value: 1}),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=language, now=NOW
        )
        assert [item.code for item in ranked] == [lower_stage, higher_stage]
        assert ranked[0].score == pytest.approx(ranked[1].score * 1.25)

    def test_cefr_at_or_below_doubles_above_level_patterns(self):
        submissions = [
            snap(1, {PatternCode.KAS_GEN.value: 1, PatternCode.ART_GEN.value: 1}),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.A2, language=Language.DE, now=NOW
        )
        assert [item.code for item in ranked] == [
            PatternCode.ART_GEN,
            PatternCode.KAS_GEN,
        ]
        assert ranked[0].score == pytest.approx(ranked[1].score * 2.0)

    def test_degraded_analyses_are_downweighted(self):
        submissions = [
            snap(1, {PatternCode.KAS_DAT.value: 1}, degraded=True),
            snap(1, {PatternCode.KAS_PREP.value: 1}, degraded=False),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=Language.DE, now=NOW
        )
        assert [item.code for item in ranked] == [
            PatternCode.KAS_PREP,
            PatternCode.KAS_DAT,
        ]
        assert ranked[1].score == pytest.approx(ranked[0].score * 0.5)

    def test_recent_targets_cooldown_rotates_task_priority(self):
        submissions = [
            snap(1, {PatternCode.KAS_PREP.value: 2, PatternCode.KAS_DAT.value: 1}),
        ]
        without_cooldown = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=Language.DE, now=NOW
        )
        assert [item.code for item in without_cooldown] == [
            PatternCode.KAS_PREP,
            PatternCode.KAS_DAT,
        ]

        with_cooldown = score_patterns(
            submissions,
            user_cefr=CEFRLevel.B1,
            language=Language.DE,
            now=NOW,
            recent_targets=[[PatternCode.KAS_PREP]],
        )
        assert [item.code for item in with_cooldown] == [
            PatternCode.KAS_DAT,
            PatternCode.KAS_PREP,
        ]

    def test_ignores_untreatable_other_language_and_unknown_codes(self):
        submissions = [
            snap(
                1,
                {
                    PatternCode.WORTW.value: 5,
                    PatternCode.SONST.value: 3,
                    PatternCode.FR_GEN.value: 4,
                    "NO-SUCH-CODE": 2,
                    PatternCode.ART_GEN.value: 1,
                },
            ),
        ]
        ranked = score_patterns(
            submissions, user_cefr=CEFRLevel.B1, language=Language.DE, now=NOW
        )
        assert [item.code for item in ranked] == [PatternCode.ART_GEN]


class TestStabilizingAndSummary:
    def test_pattern_transitions_from_focus_to_improving_to_stabilizing(self):
        day1 = [snap(3, {PatternCode.FR_GEN.value: 1, PatternCode.FR_IMP.value: 1})]
        s1 = build_ledger_summary(
            day1, user_cefr=CEFRLevel.A2, language=Language.FR, now=NOW
        )
        assert [(i.pattern_code, i.status) for i in s1.focus] == [
            (PatternCode.FR_GEN, PatternStatusKind.FOCUS),
            (PatternCode.FR_IMP, PatternStatusKind.FOCUS),
        ]
        assert s1.stabilizing == []

        day2 = [*day1, snap(2, {PatternCode.FR_GEN.value: 1})]
        s2 = build_ledger_summary(
            day2, user_cefr=CEFRLevel.A2, language=Language.FR, now=NOW
        )
        assert {i.pattern_code: i.status for i in s2.focus} == {
            PatternCode.FR_GEN: PatternStatusKind.FOCUS,
            PatternCode.FR_IMP: PatternStatusKind.IMPROVING,
        }
        assert s2.stabilizing == []

        day3 = [*day2, snap(1, {PatternCode.FR_GEN.value: 1})]
        s3 = build_ledger_summary(
            day3, user_cefr=CEFRLevel.A2, language=Language.FR, now=NOW
        )
        assert [i.pattern_code for i in s3.focus] == [PatternCode.FR_GEN]
        assert [(i.pattern_code, i.status) for i in s3.stabilizing] == [
            (PatternCode.FR_IMP, PatternStatusKind.STABILIZING)
        ]

    def test_stabilizing_patterns_are_ordered_oldest_last_error_first(self):
        submissions = [
            snap(20, {PatternCode.FR_AUX.value: 1}),
            snap(10, {PatternCode.FR_GEN.value: 1}),
            snap(3, {}),
            snap(1, {}),
        ]
        assert stabilizing_patterns(submissions, language=Language.FR, now=NOW) == [
            PatternCode.FR_AUX,
            PatternCode.FR_GEN,
        ]


_ALL_CODES = [code.value for code in PatternCode]
_ERROR_MAP = st.dictionaries(
    st.sampled_from(_ALL_CODES),
    st.integers(min_value=0, max_value=5),
    max_size=5,
)
_SNAPSHOT_ST = st.builds(
    lambda days, words, errors, degraded: SubmissionSnapshot(
        submitted_at=NOW - timedelta(days=days),
        word_count=words,
        error_counts=errors,
        degraded=degraded,
    ),
    days=st.integers(min_value=0, max_value=70),
    words=st.integers(min_value=0, max_value=300),
    errors=_ERROR_MAP,
    degraded=st.booleans(),
)


class TestWeaknessProperties:
    @settings(max_examples=80)
    @given(
        submissions=st.lists(_SNAPSHOT_ST, max_size=12),
        cefr=st.sampled_from(list(CEFRLevel)),
        language=st.sampled_from(list(Language)),
    )
    def test_scores_are_valid_finite_and_filtered_to_treatable_language_codes(
        self,
        submissions: list[SubmissionSnapshot],
        cefr: CEFRLevel,
        language: Language,
    ):
        ranked = score_patterns(submissions, user_cefr=cefr, language=language, now=NOW)
        assert ranked == score_patterns(
            submissions, user_cefr=cefr, language=language, now=NOW
        )
        scores = [item.score for item in ranked]
        assert scores == sorted(scores, reverse=True)
        for item in ranked:
            meta = TAXONOMY[item.code]
            assert meta["language"] == language
            assert meta["treatable"] is True
            assert item.score > 0

    @settings(max_examples=60)
    @given(
        base_errors=st.integers(min_value=1, max_value=4),
        extra_errors=st.integers(min_value=0, max_value=4),
        extra_reveals=st.integers(min_value=0, max_value=3),
    )
    def test_more_errors_or_reveals_never_lower_a_patterns_score(
        self, base_errors: int, extra_errors: int, extra_reveals: int
    ):
        code = PatternCode.WO_VF
        base = score_patterns(
            [snap(1, {code.value: base_errors})],
            user_cefr=CEFRLevel.B1,
            language=Language.DE,
            now=NOW,
        )[0].score
        more_errors = score_patterns(
            [snap(1, {code.value: base_errors + extra_errors})],
            user_cefr=CEFRLevel.B1,
            language=Language.DE,
            now=NOW,
        )[0].score
        more_reveals = score_patterns(
            [snap(1, {code.value: base_errors})],
            user_cefr=CEFRLevel.B1,
            language=Language.DE,
            now=NOW,
            l5_reveals={code: extra_reveals},
        )[0].score
        assert more_errors >= base
        assert more_reveals >= base


@pytest.mark.asyncio
class TestWeaknessServiceAndEndpoint:
    async def test_ledger_endpoint_reports_focus_l5_and_stabilizing(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        verified_user.cefr_level = CEFRLevel.B1
        verified_user.target_language = Language.FR
        now = datetime.now(UTC)

        db_session.add_all(
            [
                FirstSubmissionStats(
                    user_id=verified_user.id,
                    language=Language.FR,
                    cefr_level=CEFRLevel.B1,
                    submitted_at=now - timedelta(days=5),
                    word_count=40,
                    error_counts={PatternCode.FR_AUX.value: 1},
                    analyzer_version=ANALYZER_VERSION,
                    answers_writing_task=False,
                    degraded=False,
                ),
                FirstSubmissionStats(
                    user_id=verified_user.id,
                    language=Language.FR,
                    cefr_level=CEFRLevel.B1,
                    submitted_at=now - timedelta(days=2),
                    word_count=40,
                    error_counts={
                        PatternCode.FR_GEN.value: 1,
                        PatternCode.FR_IMP.value: 1,
                    },
                    analyzer_version=ANALYZER_VERSION,
                    answers_writing_task=False,
                    degraded=False,
                ),
                FirstSubmissionStats(
                    user_id=verified_user.id,
                    language=Language.FR,
                    cefr_level=CEFRLevel.B1,
                    submitted_at=now - timedelta(days=1),
                    word_count=40,
                    error_counts={PatternCode.FR_IMP.value: 1},
                    analyzer_version=ANALYZER_VERSION,
                    answers_writing_task=False,
                    degraded=False,
                ),
            ]
        )

        draft = Draft(
            user_id=verified_user.id,
            language=Language.FR,
            cefr_level=CEFRLevel.B1,
            last_submitted_at=now - timedelta(days=1),
        )
        db_session.add(draft)
        await db_session.flush()
        submission = Submission(draft_id=draft.id, number=1)
        db_session.add(submission)
        await db_session.flush()
        db_session.add(
            DraftCard(
                submission_id=submission.id,
                position=0,
                sentence_index=0,
                quote="j'ai allé",
                pattern_code=PatternCode.FR_IMP,
                explanation="Use the imperfect for background.",
                correction="j'allais",
                correction_revealed_at=now - timedelta(days=1),
            )
        )
        await db_session.commit()

        response = await client.get(
            "/ai/ledger?language=fr", headers=auth(verified_user)
        )
        assert response.status_code == 200
        data = response.json()
        assert data["language"] == "fr"
        assert data["first_submissions_window"] == 3
        assert data["focus"] == [
            {
                "pattern_code": "FR-IMP",
                "status": "focus",
                "recent_errors": 2,
                "needed_rewrite": True,
                "drafts_affected": 2,
            },
            {
                "pattern_code": "FR-GEN",
                "status": "improving",
                "recent_errors": 1,
                "needed_rewrite": False,
                "drafts_affected": 1,
            },
        ]
        assert data["stabilizing"] == [
            {
                "pattern_code": "FR-AUX",
                "status": "stabilizing",
                "recent_errors": 1,
                "needed_rewrite": False,
                "drafts_affected": 1,
            }
        ]

        weaknesses = await client.get(
            "/ai/weaknesses?language=fr", headers=auth(verified_user)
        )
        assert weaknesses.status_code == 200
        assert weaknesses.json() == ["FR-IMP", "FR-GEN"]

    async def test_task_selection_inputs_apply_recent_task_cooldown(
        self, db_session: AsyncSession, verified_user: User
    ):
        now = datetime.now(UTC)
        db_session.add(
            FirstSubmissionStats(
                user_id=verified_user.id,
                language=Language.DE,
                cefr_level=CEFRLevel.B1,
                submitted_at=now - timedelta(days=1),
                word_count=50,
                error_counts={
                    PatternCode.KAS_PREP.value: 2,
                    PatternCode.WO_VF.value: 1,
                },
                analyzer_version=ANALYZER_VERSION,
                answers_writing_task=False,
                degraded=False,
            )
        )
        db_session.add(
            WritingTask(
                user_id=verified_user.id,
                language=Language.DE,
                cefr_level=CEFRLevel.B1,
                scenario="Previous task",
                target_patterns=[PatternCode.KAS_PREP, PatternCode.ART_GEN],
            )
        )
        await db_session.commit()

        selection = await WeaknessService.task_selection_inputs(
            db_session, verified_user.id, CEFRLevel.B1, Language.DE, now=now
        )
        assert selection.weaknesses == [PatternCode.WO_VF, PatternCode.KAS_PREP]
        assert selection.recent_targets == [[PatternCode.KAS_PREP, PatternCode.ART_GEN]]
