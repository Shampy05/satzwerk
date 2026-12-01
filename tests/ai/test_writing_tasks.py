"""Writing Tasks: Target patterns, generation checks, storage and the Draft link."""

import random
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from structlog.testing import capture_logs

from src.ai import schema
from src.ai.constants import (
    ANALYZER_VERSION,
    CEFR_RANK,
    TAXONOMY,
    CEFRLevel,
    Language,
    PatternCode,
    TaskLength,
    TextType,
)
from src.ai.drafts import DraftService
from src.ai.models import Draft, FirstSubmissionStats, WritingTask
from src.ai.prompts import build_writing_task_messages, get_writing_task_system_prompt
from src.ai.schema import Analysis, Requirement, WordBankEntry
from src.ai.service import AnalyzerResult
from src.ai.writing_tasks import (
    EXAM_TASKS,
    exam_task,
    fill_target_patterns,
    pick_text_type,
    task_problems,
)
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


WORD_BANK = [
    WordBankEntry(lemma="der Nachbar", english="neighbour"),
    WordBankEntry(lemma="das Paket", english="parcel"),
    WordBankEntry(lemma="klingeln", english="to ring (a doorbell)"),
    WordBankEntry(lemma="die Tür", english="door"),
]


def generated(
    codes: list[PatternCode], word_bank: list[WordBankEntry] = WORD_BANK
) -> schema.WritingTask:
    return schema.WritingTask(
        scenario="Your parcel went to the neighbour downstairs. Text your flatmate.",
        requirements=[
            Requirement(pattern_code=code, text=f"Something that needs {code}.")
            for code in codes
        ],
        word_bank=word_bank,
    )


def echo_target_patterns(messages) -> schema.WritingTask:
    """A fake generator that writes one requirement per Target pattern it is given."""
    content = messages[-1].content
    codes = [code for code in PatternCode if f"- {code} (" in content]
    return generated(codes)


async def add_weaknesses(
    db: AsyncSession,
    user: User,
    counts: dict[PatternCode, int],
    *,
    language: Language = Language.DE,
    cefr_level: CEFRLevel = CEFRLevel.B1,
) -> None:
    db.add(
        FirstSubmissionStats(
            user_id=user.id,
            language=language,
            cefr_level=cefr_level,
            submitted_at=datetime.now(UTC),
            word_count=50,
            error_counts={code.value: n for code, n in counts.items()},
            analyzer_version=ANALYZER_VERSION,
            answers_writing_task=False,
            degraded=False,
        )
    )
    await db.commit()


class TestFillTargetPatterns:
    @pytest.mark.invariant(11)
    def test_takes_the_top_two_weaknesses(self):
        weaknesses = [PatternCode.WO_VF, PatternCode.KAS_DAT, PatternCode.ADJ_END]
        assert fill_target_patterns(weaknesses, CEFRLevel.B1, Language.DE) == [
            PatternCode.WO_VF,
            PatternCode.KAS_DAT,
        ]

    @pytest.mark.parametrize("language", list(Language))
    @pytest.mark.parametrize("cefr_level", list(CEFRLevel))
    def test_fills_empty_slots_from_treatable_codes_at_or_below_the_level(
        self, language: Language, cefr_level: CEFRLevel
    ):
        for seed in range(20):
            chosen = fill_target_patterns(
                [], cefr_level, language, rng=random.Random(seed)
            )
            assert len(chosen) == 2
            assert len(set(chosen)) == 2
            for code in chosen:
                meta = TAXONOMY[code]
                assert meta["language"] == language
                assert meta["treatable"]
                assert CEFR_RANK[meta["cefr"]] <= CEFR_RANK[cefr_level]

    def test_one_weakness_keeps_its_slot_and_the_fill_differs(self):
        for seed in range(20):
            chosen = fill_target_patterns(
                [PatternCode.ART_GEN],
                CEFRLevel.A1,
                Language.DE,
                rng=random.Random(seed),
            )
            assert chosen[0] == PatternCode.ART_GEN
            assert chosen[1] != PatternCode.ART_GEN

    def test_slot_two_prefers_stabilizing_pattern_for_check_in(self):
        chosen = fill_target_patterns(
            [PatternCode.WO_VF, PatternCode.KAS_DAT],
            CEFRLevel.B1,
            Language.DE,
            stabilizing=[PatternCode.ART_GEN],
        )
        assert chosen == [PatternCode.WO_VF, PatternCode.ART_GEN]

    def test_slot_two_prefers_distinct_group_over_same_group_weakness(self):
        chosen = fill_target_patterns(
            [PatternCode.KAS_AKK, PatternCode.KAS_DAT, PatternCode.V_KONJ],
            CEFRLevel.B1,
            Language.DE,
        )
        assert chosen == [PatternCode.KAS_AKK, PatternCode.V_KONJ]

    def test_short_task_avoids_pairing_two_syntactic_stage_patterns_when_possible(self):
        chosen = fill_target_patterns(
            [PatternCode.WO_V2, PatternCode.PRO_REL, PatternCode.KAS_DAT],
            CEFRLevel.B1,
            Language.DE,
            task_length=TaskLength.SHORT,
        )
        assert chosen == [PatternCode.WO_V2, PatternCode.KAS_DAT]

    def test_cold_start_fill_avoids_recent_targets(self):
        recent = [
            [PatternCode.WO_V2, PatternCode.ART_GEN],
            [PatternCode.KAS_AKK, PatternCode.V_KONJ],
        ]
        blocked = {c for pair in recent for c in pair}
        for seed in range(20):
            chosen = fill_target_patterns(
                [],
                CEFRLevel.A2,
                Language.DE,
                recent_targets=recent,
                rng=random.Random(seed),
            )
            assert not (set(chosen) & blocked)


class TestTaskChecks:
    TARGETS = (PatternCode.WO_VF, PatternCode.ART_GEN)

    def test_a_good_task_has_no_problems(self):
        assert (
            task_problems(generated(list(self.TARGETS[::-1])), list(self.TARGETS)) == {}
        )

    @pytest.mark.invariant(11)
    @pytest.mark.parametrize(
        "codes",
        [
            [PatternCode.WO_VF],
            [PatternCode.WO_VF, PatternCode.KAS_DAT],
            [PatternCode.WO_VF, PatternCode.ART_GEN, PatternCode.ART_GEN],
        ],
    )
    def test_requirements_must_match_the_target_patterns(
        self, codes: list[PatternCode]
    ):
        assert set(task_problems(generated(codes), list(self.TARGETS))) == {
            "requirements"
        }

    @pytest.mark.parametrize("size", [3, 7])
    def test_the_word_bank_has_four_to_six_entries(self, size: int):
        bank = [
            WordBankEntry(lemma=f"das Wort{i}", english="word") for i in range(size)
        ]
        problems = task_problems(
            generated(list(self.TARGETS), bank), list(self.TARGETS)
        )
        assert set(problems) == {"word_bank"}

    def test_no_field_may_be_empty(self):
        bank = [*WORD_BANK[:3], WordBankEntry(lemma="die Tür", english=" ")]
        assert set(
            task_problems(generated(list(self.TARGETS), bank), list(self.TARGETS))
        ) == {"empty"}


class TestLeakCheck:
    @pytest.mark.parametrize(
        ("target", "lemma"),
        [
            (PatternCode.V_REFL, "sich beeilen"),
            (PatternCode.FR_REFL, "se reposer"),
            (PatternCode.FR_REFL, "s'appeler"),
            (PatternCode.FR_INF, "commencer à"),
            (PatternCode.PREP_W, "warten auf"),
        ],
    )
    def test_a_word_bank_entry_may_not_show_a_target_form(
        self, target: PatternCode, lemma: str
    ):
        targets = [target, PatternCode.WO_VF]
        bank = [*WORD_BANK[:3], WordBankEntry(lemma=lemma, english="x")]
        assert set(task_problems(generated(targets, bank), targets)) == {"leak"}

    def test_the_same_entry_is_fine_when_its_pattern_is_not_a_target(self):
        targets = [PatternCode.WO_VF, PatternCode.ART_GEN]
        bank = [*WORD_BANK[:3], WordBankEntry(lemma="sich beeilen", english="hurry")]
        assert task_problems(generated(targets, bank), targets) == {}

    def test_a_gender_trigger_may_not_carry_its_article(self):
        targets = [PatternCode.ART_GEN, PatternCode.WO_VF]
        task = generated(targets)
        task.requirements[0].text = "Describe *das Duschgel* you lost."
        assert set(task_problems(task, targets)) == {"leak"}

    def test_word_bank_nouns_keep_their_article_for_gender_targets(self):
        targets = [PatternCode.ART_GEN, PatternCode.FR_GEN]
        assert "leak" not in task_problems(generated(targets), targets)

    def test_a_reflexive_trigger_word_is_a_leak(self):
        targets = [PatternCode.V_REFL, PatternCode.WO_VF]
        task = generated(targets)
        task.requirements[0].text = "Say what you look forward to, using *sich freuen*."
        assert set(task_problems(task, targets)) == {"leak"}


class TestJargonCheck:
    @pytest.mark.parametrize(
        "text",
        [
            "Mention two things, using the correct articles.",
            "Say what you'll do, using a reflexive verb.",
            "Use a separable verb to say when you'll call.",
        ],
    )
    def test_requirements_use_no_grammar_terms(self, text: str):
        targets = [PatternCode.WO_VF, PatternCode.ART_GEN]
        task = generated(targets)
        task.requirements[1].text = text
        assert set(task_problems(task, targets)) == {"jargon"}

    def test_a_trigger_word_is_not_jargon(self):
        targets = [PatternCode.WO_VF, PatternCode.ART_GEN]
        task = generated(targets)
        task.requirements[0].text = "Give a reason, using *dass*."
        assert task_problems(task, targets) == {}


class TestPickTextType:
    """Any picks the Text type the learner has had least recently (L32)."""

    def test_a_type_never_used_comes_before_any_used_one(self):
        now = datetime.now(UTC)
        last_used = {t: now for t in TextType if t != TextType.STORY}
        assert pick_text_type(last_used) == TextType.STORY

    def test_with_every_type_used_the_oldest_wins(self):
        now = datetime.now(UTC)
        last_used = {t: now for t in TextType}
        last_used[TextType.OPINION] = now - timedelta(days=3)
        last_used[TextType.MESSAGE] = now - timedelta(days=1)
        assert pick_text_type(last_used) == TextType.OPINION

    def test_ties_among_unused_types_are_broken_at_random(self):
        picks = {pick_text_type({}, rng=random.Random(seed)) for seed in range(40)}
        assert picks == set(TextType)


class TestExamTask:
    """The exam tag needs Text type, CEFR level and Task length to match (L37)."""

    @pytest.mark.parametrize(
        ("language", "level", "text_type", "length", "expected"),
        [
            (
                Language.DE,
                CEFRLevel.B1,
                TextType.OPINION,
                TaskLength.MEDIUM,
                "Goethe B1 · Schreiben Teil 2",
            ),
            (
                Language.DE,
                CEFRLevel.A2,
                TextType.MESSAGE,
                TaskLength.SHORT,
                "Goethe A2 · Schreiben Teil 1",
            ),
            (
                Language.FR,
                CEFRLevel.A2,
                TextType.STORY,
                TaskLength.MEDIUM,
                "DELF A2 · Exercice 1",
            ),
        ],
    )
    def test_a_matching_exam_task_is_named(
        self,
        language: Language,
        level: CEFRLevel,
        text_type: TextType,
        length: TaskLength,
        expected: str,
    ):
        assert exam_task(language, level, text_type, length) == expected

    def test_a_different_length_gets_no_tag(self):
        story = (Language.FR, CEFRLevel.A2, TextType.STORY)
        assert exam_task(*story, TaskLength.SHORT) is None
        assert exam_task(*story, TaskLength.LONG) is None

    @pytest.mark.parametrize("level", [CEFRLevel.B1, CEFRLevel.B2])
    def test_delf_b1_and_b2_are_longer_than_any_task(self, level: CEFRLevel):
        assert all(
            exam_task(Language.FR, level, t, n) is None
            for t in TextType
            for n in TaskLength
        )

    def test_each_language_names_its_own_exam(self):
        exams = {Language.DE: "Goethe ", Language.FR: "DELF "}
        for (language, level, _, _), name in EXAM_TASKS.items():
            assert name.startswith(exams[language] + level), name


class TestWritingTaskPrompt:
    @pytest.mark.invariant(11)
    def test_target_patterns_length_and_text_type_are_passed_in(self):
        content = build_writing_task_messages(
            CEFRLevel.A2,
            [PatternCode.WO_VF, PatternCode.ART_GEN],
            TaskLength.MEDIUM,
            TextType.COMPLAINT,
            Language.DE,
            critique="The word bank needs 4 to 6 entries, not 2.",
        )[-1].content
        assert "- WO-VF (" in content
        assert "- ART-GEN (" in content
        assert "about 60 words" in content
        assert "Text Type: Complaint (formal" in content
        assert "not 2." in content

    @pytest.mark.invariant(11)
    @pytest.mark.parametrize("language", list(Language))
    def test_the_model_no_longer_sees_the_taxonomy(self, language: Language):
        prompt = get_writing_task_system_prompt(language)
        assert all(f"- {code} (" not in prompt for code in PatternCode)


@pytest.mark.asyncio
class TestGenerateWritingTask:
    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_generating_a_task_stores_it(
        self,
        mock_llm: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        await add_weaknesses(
            db_session,
            verified_user,
            {PatternCode.KAS_PREP: 5, PatternCode.WO_VF: 3, PatternCode.ADJ_END: 1},
        )
        mock_llm.ainvoke = AsyncMock(side_effect=echo_target_patterns)

        response = await client.post(
            "/ai/writing-tasks",
            json={
                "target_level": "A2",
                "language": "de",
                "length": "medium",
                "text_type": "formal_email",
            },
            headers=auth(verified_user),
        )

        assert response.status_code == 201
        data = response.json()
        assert data["target_patterns"] == ["KAS-PREP", "WO-VF"]
        assert [r["pattern_code"] for r in data["requirements"]] == [
            "KAS-PREP",
            "WO-VF",
        ]
        assert data["word_bank"][0] == {"lemma": "der Nachbar", "english": "neighbour"}
        assert data["task_length"] == "medium"
        assert data["text_type"] == "formal_email"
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
        assert task.target_patterns == ["KAS-PREP", "WO-VF"]
        assert task.task_length == "medium"
        assert task.text_type == "formal_email"
        assert task.requirements == data["requirements"]
        assert task.word_bank == data["word_bank"]

    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_length_defaults_to_short(
        self, mock_llm: AsyncMock, client: AsyncClient, verified_user: User
    ):
        mock_llm.ainvoke = AsyncMock(side_effect=echo_target_patterns)

        response = await client.post(
            "/ai/writing-tasks", json={}, headers=auth(verified_user)
        )

        assert response.status_code == 201
        assert response.json()["task_length"] == "short"
        assert "about 30 words" in mock_llm.ainvoke.call_args.args[0][-1].content

    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_a_rejected_task_is_regenerated_with_the_critique(
        self,
        mock_llm: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        await add_weaknesses(
            db_session,
            verified_user,
            {PatternCode.WO_VF: 3, PatternCode.ART_GEN: 2},
        )
        mock_llm.ainvoke = AsyncMock(
            side_effect=[
                generated([PatternCode.WO_VF, PatternCode.KAS_GEN]),
                generated([PatternCode.WO_VF, PatternCode.ART_GEN]),
            ]
        )

        response = await client.post(
            "/ai/writing-tasks",
            json={"target_level": "B1", "language": "de"},
            headers=auth(verified_user),
        )

        assert response.status_code == 201
        assert response.json()["target_patterns"] == ["WO-VF", "ART-GEN"]
        assert mock_llm.ainvoke.await_count == 2
        retry = mock_llm.ainvoke.await_args_list[1].args[0][-1].content
        assert "previous task was rejected" in retry

    @patch("src.ai.writing_tasks.sentry_sdk.capture_message")
    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_a_rejection_log_names_the_grammar_terms_and_the_task(
        self,
        mock_llm: AsyncMock,
        mock_capture,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        await add_weaknesses(
            db_session, verified_user, {PatternCode.WO_VF: 3, PatternCode.ART_GEN: 2}
        )
        task = generated([PatternCode.WO_VF, PatternCode.ART_GEN])
        task.requirements[0].text = "Use a subordinate clause with *weil*."
        mock_llm.ainvoke = AsyncMock(return_value=task)

        with capture_logs() as logs:
            await client.post(
                "/ai/writing-tasks",
                json={"target_level": "B1", "language": "de", "text_type": "story"},
                headers=auth(verified_user),
            )

        rejected = [e for e in logs if e["event"] == "writing_task.rejected"]
        failed = [e for e in logs if e["event"] == "writing_task.failed"]
        assert len(rejected) == 3
        assert rejected[0]["jargon"] == ["clause", "subordinate"]
        assert sorted(rejected[0]["target_patterns"]) == ["ART-GEN", "WO-VF"]
        assert rejected[0]["text_type"] == "story"
        assert failed[0]["text_type"] == "story"
        assert sorted(failed[0]["target_patterns"]) == ["ART-GEN", "WO-VF"]

    @patch("src.ai.writing_tasks.sentry_sdk.capture_message")
    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_three_rejections_fail_and_store_nothing(
        self,
        mock_llm: AsyncMock,
        mock_capture,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        mock_llm.ainvoke = AsyncMock(return_value=generated([], word_bank=[]))

        response = await client.post(
            "/ai/writing-tasks", json={}, headers=auth(verified_user)
        )

        assert response.status_code == 422
        assert response.json()["error"] == "domain_error"
        assert mock_llm.ainvoke.await_count == 3
        mock_capture.assert_called_once()
        stored = await db_session.scalars(select(WritingTask.id))
        assert stored.all() == []

    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_consecutive_tasks_rotate_targets_via_cooldown(
        self,
        mock_llm: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        await add_weaknesses(
            db_session,
            verified_user,
            {
                PatternCode.KAS_PREP: 2,
                PatternCode.WO_VF: 2,
                PatternCode.V_TEMP: 2,
            },
        )
        mock_llm.ainvoke = AsyncMock(side_effect=echo_target_patterns)

        first = await client.post(
            "/ai/writing-tasks",
            json={"target_level": "B1", "language": "de"},
            headers=auth(verified_user),
        )
        second = await client.post(
            "/ai/writing-tasks",
            json={"target_level": "B1", "language": "de"},
            headers=auth(verified_user),
        )

        assert first.status_code == 201
        assert second.status_code == 201
        first_targets = first.json()["target_patterns"]
        second_targets = second.json()["target_patterns"]
        assert second_targets != first_targets
        assert PatternCode.V_TEMP.value in set(first_targets) | set(second_targets)

    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_any_picks_the_type_the_learner_has_not_had(
        self,
        mock_llm: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        for text_type in TextType:
            if text_type != TextType.COMPLAINT:
                task = await stored_task(db_session, verified_user)
                task.text_type = text_type
        french = await stored_task(db_session, verified_user, language=Language.FR)
        french.text_type = TextType.COMPLAINT
        await db_session.commit()
        mock_llm.ainvoke = AsyncMock(side_effect=echo_target_patterns)

        response = await client.post(
            "/ai/writing-tasks",
            json={"language": "de", "text_type": "any"},
            headers=auth(verified_user),
        )

        assert response.status_code == 201
        assert response.json()["text_type"] == "complaint"
        assert "Text Type: Complaint" in mock_llm.ainvoke.call_args.args[0][-1].content

    @patch("src.ai.writing_tasks.structured_writing_task_llm")
    async def test_the_response_names_a_matching_exam_task(
        self, mock_llm: AsyncMock, client: AsyncClient, verified_user: User
    ):
        mock_llm.ainvoke = AsyncMock(side_effect=echo_target_patterns)

        matching = await client.post(
            "/ai/writing-tasks",
            json={
                "target_level": "B1",
                "language": "de",
                "length": "medium",
                "text_type": "opinion",
            },
            headers=auth(verified_user),
        )
        other = await client.post(
            "/ai/writing-tasks",
            json={"target_level": "B1", "language": "de", "text_type": "opinion"},
            headers=auth(verified_user),
        )

        assert matching.json()["exam_task"] == "Goethe B1 · Schreiben Teil 2"
        assert other.json()["exam_task"] is None

    async def test_an_unknown_text_type_is_rejected(
        self, client: AsyncClient, verified_user: User
    ):
        response = await client.post(
            "/ai/writing-tasks",
            json={"text_type": "haiku"},
            headers=auth(verified_user),
        )
        assert response.status_code == 422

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
        mock_analyze.return_value = AnalyzerResult(
            Analysis(cards=[], confirmed_hypotheses=[])
        )
        task = await stored_task(db_session, verified_user)
        body = {
            "text": "Ich gehe nach Hause.",
            "language": "de",
            "target_level": "B1",
            "writing_task_id": task.id,
        }

        for _ in range(2):
            response = await client.post(
                "/ai/drafts", json=body, headers=auth(verified_user)
            )
            assert response.status_code == 201
        free = await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe nach Hause."},
            headers=auth(verified_user),
        )
        assert free.status_code == 201

        assert await draft_task_ids(db_session) == [task.id, task.id, None]

    @pytest.mark.parametrize(
        ("language", "target_level", "status"),
        [
            ("de", "B1", 404),
            ("fr", "B1", 409),
            ("de", "A2", 409),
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
                "text": "Ich gehe nach Hause.",
                "language": language,
                "target_level": target_level,
                "writing_task_id": task.id,
            },
            headers=auth(verified_user),
        )

        assert response.status_code == status
        assert response.json()["error"] == "domain_error"
        mock_analyze.assert_not_called()
        assert await draft_task_ids(db_session) == []

    @patch("src.ai.drafts.AIService.analyze_text", new_callable=AsyncMock)
    async def test_a_missing_task_is_not_found(
        self, mock_analyze: AsyncMock, client: AsyncClient, verified_user: User
    ):
        response = await client.post(
            "/ai/drafts",
            json={"text": "Ich gehe nach Hause.", "writing_task_id": 999999},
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
        mock_analyze.return_value = AnalyzerResult(
            Analysis(cards=[], confirmed_hypotheses=[])
        )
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
                    "text": "Ich gehe nach Hause.",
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
