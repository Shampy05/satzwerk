"""Writing Tasks: choosing Target patterns, generating the task, storing it.

Python chooses the Target patterns; the LLM only writes the scenario, the
Requirements and the Word bank around them (learning plan L24). Whether a
Draft actually produces each Target pattern is not checked yet.
"""

import random
import re
from typing import cast

import sentry_sdk
import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import (
    CEFR_RANK,
    TAXONOMY,
    CEFRLevel,
    Language,
    PatternCode,
    TaskLength,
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
from src.ai.service import AIService

log = structlog.get_logger(__name__)

TARGET_PATTERNS_PER_TASK = 2
# The first generation plus up to 2 regenerations.
MAX_GENERATIONS = 3
WORD_BANK_MIN, WORD_BANK_MAX = 4, 6

# Forms that give a Target pattern away, where code can see them (L23). Word
# bank lemmas and Requirement trigger words (*...*) are both checked; anything
# subtler is left to the prompt.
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
# A Requirement says what to express; its Pattern name is shown beside it, so
# grammar terms only turn it into a grammar exercise (L22).
_JARGON = re.compile(
    r"\b(grammar|grammatical|article|gender|reflexive|pronominal|pronoun|determiner|"
    r"subjunctive|conjugat\w*|declen\w*|separable|subordinate|clause|participle|"
    r"accusative|dative|genitive|nominative|infinitive|masculine|feminine|neuter)s?\b",
    re.IGNORECASE,
)


def fill_target_patterns(
    weaknesses: list[PatternCode],
    cefr_level: CEFRLevel,
    language: Language,
    rng: random.Random | None = None,
) -> list[PatternCode]:
    """The top Weaknesses, with empty slots filled at random.

    The fill comes from treatable codes of the language at or below the
    learner's level: a stopgap until the Review pattern (L10) replaces it.
    """
    chosen = weaknesses[:TARGET_PATTERNS_PER_TASK]
    pool = [
        code
        for code, meta in TAXONOMY.items()
        if meta["language"] == language
        and meta["treatable"]
        and CEFR_RANK[meta["cefr"]] <= CEFR_RANK[cefr_level]
        and code not in chosen
    ]
    missing = TARGET_PATTERNS_PER_TASK - len(chosen)
    return chosen + (rng or random).sample(pool, k=min(missing, len(pool)))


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
    jargon = sorted(
        {
            m.lower()
            for r in task.requirements
            for m in _JARGON.findall(_TRIGGER.sub("", r.text))
        }
    )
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
        # Word bank nouns always carry their article; only a trigger word may not.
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
        language: Language,
    ) -> GeneratedWritingTask:
        """Generate a task around fixed Target patterns, regenerating on a failed check."""
        critique: str | None = None
        for attempt in range(1, MAX_GENERATIONS + 1):
            messages = build_writing_task_messages(
                cefr_level=cefr_level,
                target_patterns=target_patterns,
                task_length=task_length,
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
            log.info("writing_task.rejected", attempt=attempt, checks=sorted(problems))
            critique = "\n".join(problems.values())

        labels = {"language": str(language), "cefr": str(cefr_level)}
        log.warning("writing_task.failed", attempts=MAX_GENERATIONS, **labels)
        # A 422 AppException never reaches Sentry on its own, but it means the
        # generator kept failing, so report it explicitly.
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
    ) -> WritingTaskResponse:
        """Choose Target patterns, generate a Writing Task around them, store it."""
        weaknesses = await AIService.get_top_weaknesses(
            db=db, user_id=user_id, user_cefr=cefr_level, language=language
        )
        target_patterns = fill_target_patterns(weaknesses, cefr_level, language)
        generated = await WritingTaskService.generate(
            cefr_level, target_patterns, task_length, language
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
            language=str(language),
        )
        return WritingTaskResponse(
            id=task.id,
            language=language,
            cefr_level=cefr_level,
            task_length=task_length,
            scenario=task.scenario,
            target_patterns=target_patterns,
            requirements=requirements,
            word_bank=generated.word_bank,
        )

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
            # Someone else's task is indistinguishable from a missing one.
            raise WritingTaskNotFoundException()
        if task.language != language:
            raise WritingTaskMismatchException("language")
        if task.cefr_level != cefr_level:
            raise WritingTaskMismatchException("CEFR level")
