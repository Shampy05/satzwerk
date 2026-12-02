"""Server-owned Draft history and Repair accounting (ADR 0001).

The server keeps every Submission's Cards, so it decides what was Repaired.
The client never claims a Repair, and L5 is only served on request, so a
reveal is always recorded.
"""

from collections import Counter
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import NamedTuple

import structlog
from sqlalchemy import delete, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.analysable import unanalysable_reason
from src.ai.constants import ANALYZER_VERSION, CEFRLevel, Language, PatternCode
from src.ai.exceptions import (
    CardNotFoundException,
    CorrectionNotAvailableException,
    DraftCompletedException,
    DraftNotFoundException,
    UnanalysableSubmissionException,
)
from src.ai.metrics import submission_rejections
from src.ai.models import (
    Draft,
    DraftCard,
    FirstSubmissionStats,
    Submission,
    WritingTask,
)
from src.ai.practice import PracticeService
from src.ai.schema import (
    Analysis,
    CardFeedback,
    RevealedCorrection,
    SubmissionResult,
)
from src.ai.service import AIService
from src.ai.utils import count_words, locate_sentence
from src.ai.writing_tasks import WritingTaskService

log = structlog.get_logger(__name__)


class PurgeResult(NamedTuple):
    drafts: int
    writing_tasks: int


def compute_repair_credits(
    first: Mapping[str, int],
    latest: Mapping[str, int],
    forfeits: Mapping[str, int],
) -> dict[str, int]:
    """Repairs a Draft has earned, per pattern code.

    `first` and `latest` count Errors per code in the First and latest
    Submission. `forfeits` counts revealed Corrections whose Card is gone from
    the latest Submission (revealed, then fixed). Only First-submission Errors
    can be Repaired, so errors new in a Revision only ever reduce the credit.
    """
    credits: dict[str, int] = {}
    for code, first_count in first.items():
        fixed = max(0, first_count - latest.get(code, 0))
        credit = max(0, fixed - min(forfeits.get(code, 0), first_count))
        if credit:
            credits[code] = credit
    return credits


def same_error(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """Whether two (pattern code, quote) Cards point at the same Error.

    The LLM often quotes one Error with a different span in consecutive
    Submissions ("weil ich habe keine Zeit", then "ich habe keine Zeit"), so
    one quote containing the other counts as the same Error. It is still an
    exact substring check, with no fuzzy matching.
    """
    (code_a, quote_a), (code_b, quote_b) = a, b
    quote_a, quote_b = quote_a.strip(), quote_b.strip()
    return code_a == code_b and (quote_a in quote_b or quote_b in quote_a)


def count_forfeits(
    revealed: list[tuple[str, str]], latest: list[tuple[str, str]]
) -> Counter[str]:
    """Count revealed Cards whose Error is gone from the latest Submission.

    A revealed Error that is still present has not been fixed yet, so it
    forfeits nothing. The same Error revealed in two Submissions is one
    forfeit.
    """
    gone: list[tuple[str, str]] = []
    for card in revealed:
        if any(same_error(card, other) for other in latest):
            continue
        if any(same_error(card, other) for other in gone):
            continue
        gone.append(card)
    return Counter(code for code, _ in gone)


def _now() -> datetime:
    return datetime.now(UTC)


def ensure_analysable(text: str, language: Language, *, revision: bool) -> None:
    """Turn away an Unanalysable submission before any LLM call (L28).

    It raises before anything is written, so nothing is recorded.
    """
    reason = unanalysable_reason(text, language)
    if reason is None:
        return
    submission_rejections.add(1, {"check": reason, "language": str(language)})
    log.info(
        "submission.unanalysable",
        check=reason,
        language=str(language),
        revision=revision,
    )
    raise UnanalysableSubmissionException(reason, language)


class DraftService:
    @staticmethod
    async def create(
        db: AsyncSession,
        user_id: int,
        text: str,
        cefr_level: CEFRLevel,
        language: Language,
        writing_task_id: int | None = None,
    ) -> SubmissionResult:
        """First submission: creates the Draft and records its Errors."""
        if writing_task_id is not None:
            await WritingTaskService.check_answerable(
                db, user_id, writing_task_id, language=language, cefr_level=cefr_level
            )
        ensure_analysable(text, language, revision=False)

        result = await AIService.analyze_text(
            text, cefr_level=cefr_level, language=language
        )
        analysis = result.analysis

        now = _now()
        draft = Draft(
            user_id=user_id,
            language=language,
            cefr_level=cefr_level,
            writing_task_id=writing_task_id,
            repair_credits={},
            last_submitted_at=now,
            completed_at=None if analysis.cards else now,
        )
        db.add(draft)
        await db.flush()

        cards = await DraftService._store_submission(db, draft, 1, text, analysis)
        await AIService.record_user_error(
            db, user_id, [card.pattern_code for card in analysis.cards]
        )
        db.add(
            FirstSubmissionStats(
                user_id=user_id,
                language=language,
                cefr_level=cefr_level,
                submitted_at=now,
                word_count=count_words(text),
                error_counts=dict(
                    Counter(str(card.pattern_code) for card in analysis.cards)
                ),
                analyzer_version=ANALYZER_VERSION,
                answers_writing_task=writing_task_id is not None,
                degraded=result.degraded,
            )
        )
        if draft.completed_at is not None:
            await PracticeService.record(db, user_id, language, now)
        await db.commit()

        log.info(
            "draft.submitted",
            submission_number=1,
            cards_count=len(cards),
            completed=draft.completed_at is not None,
            answers_writing_task=writing_task_id is not None,
            language=str(language),
        )
        return DraftService._result(draft, 1, cards, analysis)

    @staticmethod
    async def revise(
        db: AsyncSession, user_id: int, draft_id: int, text: str
    ) -> SubmissionResult:
        """A Revision: stores its Cards and settles the Draft's Repairs."""
        draft = await DraftService._get_owned(db, user_id, draft_id)
        if draft.completed_at is not None:
            raise DraftCompletedException()
        ensure_analysable(text, draft.language, revision=True)

        analysis = (
            await AIService.analyze_text(
                text, cefr_level=draft.cefr_level, language=draft.language
            )
        ).analysis

        draft = await DraftService._get_owned(db, user_id, draft_id, lock=True)
        if draft.completed_at is not None:
            raise DraftCompletedException()

        number = (await DraftService._latest_number(db, draft.id)) + 1
        previous = await DraftService._submission_cards(db, draft.id, number - 1)
        cards = await DraftService._store_submission(db, draft, number, text, analysis)

        new_credits = await DraftService._compute_credits(db, draft.id, cards)
        earned, lost = DraftService._credit_changes(draft.repair_credits, new_credits)
        await AIService.remove_user_errors(db, user_id, earned)
        await AIService.record_user_error(db, user_id, list(Counter(lost).elements()))

        now = _now()
        await PracticeService.record(db, user_id, draft.language, now)
        draft.repair_credits = new_credits
        draft.last_submitted_at = now
        if not cards:
            draft.completed_at = now
        await db.commit()

        log.info(
            "draft.submitted",
            submission_number=number,
            cards_count=len(cards),
            completed=draft.completed_at is not None,
            repairs_earned=sum(earned.values()),
            repairs_lost=sum(lost.values()),
            language=str(draft.language),
        )
        return DraftService._result(draft, number, cards, analysis, previous)

    @staticmethod
    async def reveal_correction(
        db: AsyncSession, user_id: int, draft_id: int, card_id: int
    ) -> RevealedCorrection:
        """Serve L5 and record the reveal.

        Only Cards of an open Draft's latest Submission can be revealed, so a
        reveal always concerns an Error that is still present. Whether it
        forfeits a Repair is settled at the next Revision.
        """
        draft = await DraftService._get_owned(db, user_id, draft_id, lock=True)

        row = (
            await db.execute(
                select(DraftCard, Submission.number)
                .join(Submission, DraftCard.submission_id == Submission.id)
                .where(DraftCard.id == card_id, Submission.draft_id == draft.id)
            )
        ).one_or_none()
        if row is None:
            raise CardNotFoundException()
        card, number = row

        if (
            draft.completed_at is not None
            or number != await DraftService._latest_number(db, draft.id)
        ):
            raise CorrectionNotAvailableException()

        if card.correction_revealed_at is None:
            card.correction_revealed_at = _now()
            await db.commit()
            log.info("draft.correction_revealed", language=str(draft.language))

        return RevealedCorrection(card_id=card.id, correction=card.correction)

    @staticmethod
    async def purge_expired(db: AsyncSession, retention_days: int) -> PurgeResult:
        """Delete Drafts (with their Submissions and Cards) past retention.

        Remaining un-repaired Error counts from expired Drafts are subtracted
        from `user_error_ledger` so deleted Drafts never leave permanent debt.
        A Writing Task past retention goes too, once no remaining Draft
        answers it: the link is only worth keeping while the Draft exists.
        """
        cutoff = _now() - timedelta(days=retention_days)
        expired_drafts = (
            await db.scalars(select(Draft).where(Draft.last_submitted_at < cutoff))
        ).all()
        if expired_drafts:
            expired_ids = [draft.id for draft in expired_drafts]
            first_card_rows = (
                await db.execute(
                    select(Submission.draft_id, DraftCard.pattern_code)
                    .join(DraftCard, DraftCard.submission_id == Submission.id)
                    .where(
                        Submission.draft_id.in_(expired_ids),
                        Submission.number == 1,
                    )
                )
            ).all()
            first_by_draft: dict[int, Counter[str]] = {}
            for draft_id, pattern_code in first_card_rows:
                first_by_draft.setdefault(draft_id, Counter())[str(pattern_code)] += 1

            debt_by_user: dict[int, Counter[PatternCode]] = {}
            for draft in expired_drafts:
                first_counts = first_by_draft.get(draft.id)
                if not first_counts:
                    continue
                for raw_code, first_count in first_counts.items():
                    unrepaired = max(
                        0, first_count - draft.repair_credits.get(raw_code, 0)
                    )
                    if unrepaired:
                        debt_by_user.setdefault(draft.user_id, Counter())[
                            PatternCode(raw_code)
                        ] += unrepaired

            for user_id, counts in debt_by_user.items():
                await AIService.remove_user_errors(db, user_id, dict(counts))

        drafts = await db.execute(delete(Draft).where(Draft.last_submitted_at < cutoff))
        tasks = await db.execute(
            delete(WritingTask).where(
                WritingTask.created_at < cutoff,
                ~exists().where(Draft.writing_task_id == WritingTask.id),
            )
        )
        await db.commit()
        result = PurgeResult(
            drafts=getattr(drafts, "rowcount", 0) or 0,
            writing_tasks=getattr(tasks, "rowcount", 0) or 0,
        )
        log.info(
            "drafts.purged",
            count=result.drafts,
            writing_tasks_count=result.writing_tasks,
            retention_days=retention_days,
        )
        return result

    @staticmethod
    async def _get_owned(
        db: AsyncSession, user_id: int, draft_id: int, lock: bool = False
    ) -> Draft:
        stmt = select(Draft).where(Draft.id == draft_id, Draft.user_id == user_id)
        if lock:
            stmt = stmt.with_for_update().execution_options(populate_existing=True)
        draft = await db.scalar(stmt)
        if draft is None:
            raise DraftNotFoundException()
        return draft

    @staticmethod
    async def _latest_number(db: AsyncSession, draft_id: int) -> int:
        latest = await db.scalar(
            select(func.max(Submission.number)).where(Submission.draft_id == draft_id)
        )
        return latest or 0

    @staticmethod
    async def _submission_cards(
        db: AsyncSession, draft_id: int, number: int
    ) -> list[DraftCard]:
        return list(
            (
                await db.scalars(
                    select(DraftCard)
                    .join(Submission, DraftCard.submission_id == Submission.id)
                    .where(
                        Submission.draft_id == draft_id, Submission.number == number
                    )
                )
            ).all()
        )

    @staticmethod
    async def _store_submission(
        db: AsyncSession, draft: Draft, number: int, text: str, analysis: Analysis
    ) -> list[DraftCard]:
        submission = Submission(draft_id=draft.id, number=number)
        db.add(submission)
        await db.flush()

        cards = [
            DraftCard(
                submission_id=submission.id,
                position=position,
                sentence_index=locate_sentence(text=text, quote=card.quote),
                quote=card.quote,
                pattern_code=card.pattern_code,
                explanation=card.explanation,
                correction=card.correction,
            )
            for position, card in enumerate(analysis.cards)
        ]
        db.add_all(cards)
        await db.flush()
        return cards

    @staticmethod
    async def _compute_credits(
        db: AsyncSession, draft_id: int, latest_cards: list[DraftCard]
    ) -> dict[str, int]:
        first_codes = (
            await db.scalars(
                select(DraftCard.pattern_code)
                .join(Submission, DraftCard.submission_id == Submission.id)
                .where(Submission.draft_id == draft_id, Submission.number == 1)
            )
        ).all()
        revealed = (
            await db.scalars(
                select(DraftCard)
                .join(Submission, DraftCard.submission_id == Submission.id)
                .where(
                    Submission.draft_id == draft_id,
                    DraftCard.correction_revealed_at.is_not(None),
                )
            )
        ).all()

        latest = [(str(c.pattern_code), c.quote) for c in latest_cards]
        return compute_repair_credits(
            first=Counter(str(code) for code in first_codes),
            latest=Counter(code for code, _ in latest),
            forfeits=count_forfeits(
                [(str(c.pattern_code), c.quote) for c in revealed], latest
            ),
        )

    @staticmethod
    def _credit_changes(
        old: Mapping[str, int], new: Mapping[str, int]
    ) -> tuple[dict[PatternCode, int], dict[PatternCode, int]]:
        """Split a change in credit into Repairs earned and Repairs lost."""
        earned: dict[PatternCode, int] = {}
        lost: dict[PatternCode, int] = {}
        for code in set(old) | set(new):
            delta = new.get(code, 0) - old.get(code, 0)
            if delta > 0:
                earned[PatternCode(code)] = delta
            elif delta < 0:
                lost[PatternCode(code)] = -delta
        return earned, lost

    @staticmethod
    def _result(
        draft: Draft,
        number: int,
        cards: list[DraftCard],
        analysis: Analysis,
        previous: list[DraftCard] | None = None,
    ) -> SubmissionResult:
        """`previous` is the prior Submission's Cards; None on a First submission."""
        before = [(str(c.pattern_code), c.quote) for c in previous or []]
        return SubmissionResult(
            draft_id=draft.id,
            submission_number=number,
            completed=draft.completed_at is not None,
            cards=[
                CardFeedback(
                    id=card.id,
                    sentence_index=card.sentence_index,
                    quote=card.quote,
                    pattern_code=card.pattern_code,
                    explanation=card.explanation,
                    new_in_revision=previous is not None
                    and not any(
                        same_error((str(card.pattern_code), card.quote), other)
                        for other in before
                    ),
                )
                for card in cards
            ],
            confirmed_hypotheses=analysis.confirmed_hypotheses,
        )
