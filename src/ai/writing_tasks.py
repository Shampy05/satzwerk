"""Writing Tasks: choosing Target patterns, generating the task, storing it.

Python chooses the Target patterns and, for "any", the Text type; the LLM only
writes the scenario, the Requirements and the Word bank around them (learning
plan L24, L32). Whether a Draft actually produces each Target pattern is not
checked yet.
"""

import random
import re
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Literal, cast

import sentry_sdk
import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import (
    CEFR_RANK,
    TAXONOMY,
    CEFRLevel,
    Language,
    PatternCode,
    TaskLength,
    TextType,
)
from src.ai.exceptions import (
    WritingTaskGenerationFailedException,
    WritingTaskMismatchException,
    WritingTaskNotFoundException,
)
from src.ai.llm import structured_writing_task_llm
from src.ai.metrics import WritingTaskCheck, writing_task_rejections
from src.ai.models import WritingTask
from src.ai.prompts import build_writing_task_messages
from src.ai.schema import WritingTask as GeneratedWritingTask
from src.ai.schema import WritingTaskResponse
from src.ai.weaknesses import WeaknessService

log = structlog.get_logger(__name__)

TARGET_PATTERNS_PER_TASK = 2
MAX_GENERATIONS = 3
WORD_BANK_MIN, WORD_BANK_MAX = 4, 6

_REFLEXIVE = re.compile(r"(^|\s)(sich|se|s['’])(\s|$|(?<=['’]))", re.IGNORECASE)
_GOVERNED_PREPOSITION = re.compile(
    r"\S\s+(à|de|d['’]|an|auf|aus|bei|für|gegen|mit|nach|über|um|von|vor|zu)$",
    re.IGNORECASE,
)
_ARTICLE_FIRST = re.compile(
    r"^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|le|la|les|l['’]|un|une)(\s|(?<=['’]))",
    re.IGNORECASE,
)
_TARGET_FORM_LEAKS: dict[PatternCode, re.Pattern[str]] = {
    PatternCode.V_REFL: _REFLEXIVE,
    PatternCode.FR_REFL: _REFLEXIVE,
    PatternCode.PREP_W: _GOVERNED_PREPOSITION,
    PatternCode.FR_INF: _GOVERNED_PREPOSITION,
    PatternCode.ART_GEN: _ARTICLE_FIRST,
    PatternCode.FR_GEN: _ARTICLE_FIRST,
}
_TRIGGER = re.compile(r"\*([^*\n]+)\*")
_JARGON = re.compile(
    r"\b(grammar|grammatical|article|gender|reflexive|pronominal|pronoun|determiner|"
    r"subjunctive|conjugat\w*|declen\w*|separable|subordinate|clause|participle|"
    r"accusative|dative|genitive|nominative|infinitive|masculine|feminine|neuter)s?\b",
    re.IGNORECASE,
)


EXAM_TASKS: dict[tuple[Language, CEFRLevel, TextType, TaskLength], str] = {
    (
        Language.DE,
        CEFRLevel.A1,
        TextType.MESSAGE,
        TaskLength.SHORT,
    ): "Goethe A1 · Schreiben Teil 2",
    (
        Language.DE,
        CEFRLevel.A1,
        TextType.FORMAL_EMAIL,
        TaskLength.SHORT,
    ): "Goethe A1 · Schreiben Teil 2",
    (
        Language.DE,
        CEFRLevel.A2,
        TextType.MESSAGE,
        TaskLength.SHORT,
    ): "Goethe A2 · Schreiben Teil 1",
    (
        Language.DE,
        CEFRLevel.A2,
        TextType.FORMAL_EMAIL,
        TaskLength.SHORT,
    ): "Goethe A2 · Schreiben Teil 2",
    (
        Language.DE,
        CEFRLevel.B1,
        TextType.PERSONAL_EMAIL,
        TaskLength.MEDIUM,
    ): "Goethe B1 · Schreiben Teil 1",
    (
        Language.DE,
        CEFRLevel.B1,
        TextType.OPINION,
        TaskLength.MEDIUM,
    ): "Goethe B1 · Schreiben Teil 2",
    (
        Language.DE,
        CEFRLevel.B1,
        TextType.FORMAL_EMAIL,
        TaskLength.SHORT,
    ): "Goethe B1 · Schreiben Teil 3",
    (
        Language.DE,
        CEFRLevel.B2,
        TextType.OPINION,
        TaskLength.LONG,
    ): "Goethe B2 · Schreiben Teil 1",
    (
        Language.DE,
        CEFRLevel.B2,
        TextType.FORMAL_EMAIL,
        TaskLength.LONG,
    ): "Goethe B2 · Schreiben Teil 2",
    (
        Language.FR,
        CEFRLevel.A1,
        TextType.MESSAGE,
        TaskLength.MEDIUM,
    ): "DELF A1 · Exercice 2",
    (
        Language.FR,
        CEFRLevel.A1,
        TextType.PERSONAL_EMAIL,
        TaskLength.MEDIUM,
    ): "DELF A1 · Exercice 2",
    (
        Language.FR,
        CEFRLevel.A2,
        TextType.STORY,
        TaskLength.MEDIUM,
    ): "DELF A2 · Exercice 1",
    (
        Language.FR,
        CEFRLevel.A2,
        TextType.MESSAGE,
        TaskLength.MEDIUM,
    ): "DELF A2 · Exercice 2",
    (
        Language.FR,
        CEFRLevel.A2,
        TextType.PERSONAL_EMAIL,
        TaskLength.MEDIUM,
    ): "DELF A2 · Exercice 2",
}


def exam_task(
    language: Language,
    cefr_level: CEFRLevel,
    text_type: TextType,
    task_length: TaskLength,
) -> str | None:
    """The exam writing task this Writing Task is like, if all four match (L37).

    `EXAM_TASKS` was checked against the official Goethe and DELF sample papers
    on 2026-12-01. DELF B1 (160+ words) and B2 (250+) are longer than any Task
    length, and DELF A1 asks for at least 40 words, so it sits on Medium.
    """
    return EXAM_TASKS.get((language, cefr_level, text_type, task_length))


def pick_text_type(
    last_used: Mapping[TextType, datetime], rng: random.Random | None = None
) -> TextType:
    """The Text type the learner has had least recently; unused types first (L32)."""
    unused = [t for t in TextType if t not in last_used]
    if unused:
        return (rng or random).choice(unused)
    return min(last_used, key=lambda t: last_used[t])


def _compatible_pair(
    first: PatternCode, candidate: PatternCode, task_length: TaskLength
) -> bool:
    first_meta = TAXONOMY[first]
    cand_meta = TAXONOMY[candidate]
    if cand_meta["group"] == first_meta["group"]:
        return False
    return not (
        task_length == TaskLength.SHORT
        and first_meta["stage"] is not None
        and cand_meta["stage"] is not None
    )


def _pick_second_candidate(
    candidates: Sequence[PatternCode],
    first: PatternCode,
    task_length: TaskLength,
    blocked: set[PatternCode],
) -> PatternCode | None:
    available = [c for c in candidates if c != first]
    if not available:
        return None
    for pred in (
        lambda c: c not in blocked and _compatible_pair(first, c, task_length),
        lambda c: c not in blocked,
        lambda c: _compatible_pair(first, c, task_length),
        lambda _: True,
    ):
        for code in available:
            if pred(code):
                return code
    return None


def fill_target_patterns(
    weaknesses: Sequence[PatternCode],
    cefr_level: CEFRLevel,
    language: Language,
    *,
    stabilizing: Sequence[PatternCode] = (),
    recent_targets: Sequence[Sequence[PatternCode]] = (),
    task_length: TaskLength = TaskLength.SHORT,
    rng: random.Random | None = None,
) -> list[PatternCode]:
    """Choose Target patterns: Focus Weakness, Stabilizing check-in or diverse fill.

    Slot 1 takes the top Weakness. Slot 2 prefers the stalest stabilizing pattern
    as an early Review bridge (L10), then the next Weakness from a distinct group
    (avoiding two syntactic-stage targets on Short tasks), and finally fills
    remaining slots from treatable codes at or below the learner's CEFR level
    while avoiding recently assigned Target patterns.
    """
    chosen: list[PatternCode] = []
    if weaknesses:
        chosen.append(weaknesses[0])

    latest_targets = set(recent_targets[0]) if recent_targets else set()
    recent_pool_block = {code for targets in recent_targets for code in targets}

    if len(chosen) < TARGET_PATTERNS_PER_TASK and chosen:
        second = _pick_second_candidate(
            stabilizing, chosen[0], task_length, latest_targets
        )
        if second is None:
            second = _pick_second_candidate(
                weaknesses[1:], chosen[0], task_length, set()
            )
        if second is not None:
            chosen.append(second)
    elif len(chosen) < TARGET_PATTERNS_PER_TASK and stabilizing:
        preferred = [c for c in stabilizing if c not in latest_targets]
        chosen.append(preferred[0] if preferred else stabilizing[0])
        if len(stabilizing) > 1:
            second = _pick_second_candidate(
                stabilizing[1:], chosen[0], task_length, latest_targets
            )
            if second is not None:
                chosen.append(second)

    missing = TARGET_PATTERNS_PER_TASK - len(chosen)
    if missing <= 0:
        return chosen

    base_pool = [
        code
        for code, meta in TAXONOMY.items()
        if meta["language"] == language
        and meta["treatable"]
        and CEFR_RANK[meta["cefr"]] <= CEFR_RANK[cefr_level]
        and code not in chosen
    ]
    sampler = rng or random
    while len(chosen) < TARGET_PATTERNS_PER_TASK and base_pool:
        anchor = chosen[0] if chosen else None
        candidates = [
            c
            for c in base_pool
            if c not in recent_pool_block
            and (anchor is None or _compatible_pair(anchor, c, task_length))
        ]
        if not candidates and anchor is not None:
            candidates = [
                c for c in base_pool if _compatible_pair(anchor, c, task_length)
            ]
        if not candidates:
            candidates = [c for c in base_pool if c not in recent_pool_block]
        if not candidates:
            candidates = base_pool
        pick = sampler.choice(candidates)
        chosen.append(pick)
        base_pool.remove(pick)
    return chosen


def task_problems(
    task: GeneratedWritingTask, target_patterns: list[PatternCode]
) -> dict[WritingTaskCheck, str]:
    """Deterministic checks on a generated task, as {check: critique}."""
    problems: dict[WritingTaskCheck, str] = {}
    if (
        not task.scenario.strip()
        or any(not r.text.strip() for r in task.requirements)
        or any(not e.lemma.strip() or not e.english.strip() for e in task.word_bank)
    ):
        problems["empty"] = (
            "Fill in the scenario, every requirement and every word bank entry."
        )
    if sorted(r.pattern_code for r in task.requirements) != sorted(target_patterns):
        problems["requirements"] = (
            "Write exactly one requirement for each Target pattern: "
            f"{', '.join(target_patterns)}."
        )
    leaks = _target_form_leaks(task, target_patterns)
    if leaks:
        problems["leak"] = (
            "These give a Target pattern's form away; drop the reflexive pronoun, "
            "the preposition or the article (and never name a word bank noun with "
            f"its article in a requirement): {', '.join(leaks)}."
        )
    jargon = jargon_terms(task)
    if jargon:
        problems["jargon"] = (
            "Requirements must say what to express in the situation, without grammar "
            f"terms (the pattern's name is shown next to each): {', '.join(jargon)}."
        )
    if not WORD_BANK_MIN <= len(task.word_bank) <= WORD_BANK_MAX:
        problems["word_bank"] = (
            f"The word bank needs {WORD_BANK_MIN} to {WORD_BANK_MAX} entries, "
            f"not {len(task.word_bank)}."
        )
    return problems


def jargon_terms(task: GeneratedWritingTask) -> list[str]:
    """The grammar terms in a task's Requirements, outside *trigger* words."""
    return sorted(
        {
            m.lower()
            for r in task.requirements
            for m in _JARGON.findall(_TRIGGER.sub("", r.text))
        }
    )


def _target_form_leaks(
    task: GeneratedWritingTask, target_patterns: list[PatternCode]
) -> list[str]:
    """Word bank lemmas and trigger words that show a Target pattern's form."""
    patterns = [
        _TARGET_FORM_LEAKS[c] for c in target_patterns if c in _TARGET_FORM_LEAKS
    ]
    lemmas = [e.lemma.strip() for e in task.word_bank]
    triggers = [m.strip() for r in task.requirements for m in _TRIGGER.findall(r.text)]
    leaks = []
    for text in [*lemmas, *triggers]:
        checks = [p for p in patterns if p is not _ARTICLE_FIRST or text in triggers]
        if any(p.search(text) for p in checks):
            leaks.append(f"'{text}'")
    return leaks


class WritingTaskService:
    @staticmethod
    async def generate(
        cefr_level: CEFRLevel,
        target_patterns: list[PatternCode],
        task_length: TaskLength,
        text_type: TextType,
        language: Language,
    ) -> GeneratedWritingTask:
        """Generate a task around fixed Target patterns, regenerating on a failed check."""
        critique: str | None = None
        task_labels = {
            "target_patterns": [str(c) for c in target_patterns],
            "text_type": str(text_type),
        }
        for attempt in range(1, MAX_GENERATIONS + 1):
            messages = build_writing_task_messages(
                cefr_level=cefr_level,
                target_patterns=target_patterns,
                task_length=task_length,
                text_type=text_type,
                language=language,
                critique=critique,
            )
            generated = cast(
                GeneratedWritingTask,
                await structured_writing_task_llm.ainvoke(messages),
            )
            problems = task_problems(generated, target_patterns)
            if not problems:
                return generated
            for check in problems:
                writing_task_rejections.add(1, {"check": check})
            log.info(
                "writing_task.rejected",
                attempt=attempt,
                checks=sorted(problems),
                jargon=jargon_terms(generated),
                **task_labels,
            )
            critique = "\n".join(problems.values())

        labels = {"language": str(language), "cefr": str(cefr_level)}
        log.warning(
            "writing_task.failed", attempts=MAX_GENERATIONS, **labels, **task_labels
        )
        sentry_sdk.capture_message(
            "Writing Task generation exhausted its attempts",
            level="warning",
            tags=labels,
        )
        raise WritingTaskGenerationFailedException()

    @staticmethod
    async def create(
        db: AsyncSession,
        user_id: int,
        cefr_level: CEFRLevel,
        language: Language,
        task_length: TaskLength = TaskLength.SHORT,
        text_type: TextType | Literal["any"] = "any",
    ) -> WritingTaskResponse:
        """Choose Target patterns and a Text type, generate a Writing Task, store it."""
        if text_type == "any":
            text_type = pick_text_type(
                await WritingTaskService.text_types_last_used(db, user_id, language)
            )
        selection = await WeaknessService.task_selection_inputs(
            db=db, user_id=user_id, user_cefr=cefr_level, language=language
        )
        target_patterns = fill_target_patterns(
            selection.weaknesses,
            cefr_level,
            language,
            stabilizing=selection.stabilizing,
            recent_targets=selection.recent_targets,
            task_length=task_length,
        )
        generated = await WritingTaskService.generate(
            cefr_level, target_patterns, task_length, text_type, language
        )
        requirements = sorted(
            generated.requirements,
            key=lambda r: target_patterns.index(r.pattern_code),
        )

        task = WritingTask(
            user_id=user_id,
            language=language,
            cefr_level=cefr_level,
            task_length=task_length,
            text_type=text_type,
            scenario=generated.scenario,
            target_patterns=target_patterns,
            requirements=[r.model_dump(mode="json") for r in requirements],
            word_bank=[e.model_dump(mode="json") for e in generated.word_bank],
        )
        db.add(task)
        await db.commit()

        log.info(
            "writing_task.created",
            target_patterns_count=len(target_patterns),
            task_length=str(task_length),
            text_type=str(text_type),
            language=str(language),
        )
        return WritingTaskResponse(
            id=task.id,
            language=language,
            cefr_level=cefr_level,
            task_length=task_length,
            text_type=text_type,
            exam_task=exam_task(language, cefr_level, text_type, task_length),
            scenario=task.scenario,
            target_patterns=target_patterns,
            requirements=requirements,
            word_bank=generated.word_bank,
        )

    @staticmethod
    async def text_types_last_used(
        db: AsyncSession, user_id: int, language: Language
    ) -> dict[TextType, datetime]:
        """When the learner last got each Text type in this language."""
        rows = await db.execute(
            select(WritingTask.text_type, func.max(WritingTask.created_at))
            .where(
                WritingTask.user_id == user_id,
                WritingTask.language == language,
                WritingTask.text_type.is_not(None),
            )
            .group_by(WritingTask.text_type)
        )
        return {TextType(t): last for t, last in rows.all() if t is not None}

    @staticmethod
    async def check_answerable(
        db: AsyncSession,
        user_id: int,
        task_id: int,
        language: Language,
        cefr_level: CEFRLevel,
    ) -> None:
        """Raise unless a new Draft with this language and level may answer it."""
        task = await db.scalar(
            select(WritingTask).where(
                WritingTask.id == task_id, WritingTask.user_id == user_id
            )
        )
        if task is None:
            raise WritingTaskNotFoundException()
        if task.language != language:
            raise WritingTaskMismatchException("language")
        if task.cefr_level != cefr_level:
            raise WritingTaskMismatchException("CEFR level")
