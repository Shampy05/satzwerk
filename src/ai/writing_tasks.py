"""Stored Writing Tasks (storage only).

A generated Writing Task is stored so the Drafts that answer it can link to
it. Whether a Draft actually produces each Target pattern is not checked yet.
"""

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import CEFRLevel, Language
from src.ai.exceptions import WritingTaskMismatchException, WritingTaskNotFoundException
from src.ai.models import WritingTask
from src.ai.schema import WritingTaskResponse
from src.ai.service import AIService

log = structlog.get_logger(__name__)


class WritingTaskService:
    @staticmethod
    async def create(
        db: AsyncSession, user_id: int, cefr_level: CEFRLevel, language: Language
    ) -> WritingTaskResponse:
        """Generate a Writing Task from the learner's Weaknesses and store it."""
        generated = await AIService.generate_writing_task(
            db=db, user_id=user_id, user_cefr=cefr_level, language=language
        )
        task = WritingTask(
            user_id=user_id,
            language=language,
            cefr_level=cefr_level,
            scenario=generated.scenario,
            target_patterns=generated.target_patterns,
        )
        db.add(task)
        await db.commit()

        log.info(
            "writing_task.created",
            target_patterns_count=len(task.target_patterns),
            language=str(language),
        )
        return WritingTaskResponse(
            id=task.id,
            language=language,
            cefr_level=cefr_level,
            scenario=task.scenario,
            target_patterns=task.target_patterns,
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
