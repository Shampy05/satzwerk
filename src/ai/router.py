from fastapi import APIRouter, Header, status
from fastapi.responses import HTMLResponse

import src.ai.service as ai_service
from src.ai.constants import Language, PatternCode
from src.ai.demo_assets import demo_response
from src.ai.drafts import DraftService
from src.ai.practice import PracticeService
from src.ai.schema import (
    CreateDraftRequest,
    CreateWritingTaskRequest,
    LedgerSummaryResponse,
    RevealedCorrection,
    ReviseDraftRequest,
    StreakResponse,
    SubmissionResult,
    WritingTaskResponse,
)
from src.ai.weaknesses import WeaknessService
from src.ai.writing_tasks import WritingTaskService
from src.auth.dependencies import CurrentUser
from src.dependencies import DbDep

ai_router = APIRouter(prefix="/ai", tags=["ai"])


@ai_router.get("/demo", response_class=HTMLResponse)
async def demo_ui(accept_encoding: str = Header(default="")):
    return demo_response(accept_encoding)


@ai_router.post(
    "/drafts",
    response_model=SubmissionResult,
    status_code=status.HTTP_201_CREATED,
)
async def create_draft(payload: CreateDraftRequest, user: CurrentUser, db: DbDep):
    """First submission of a new Draft. Cards carry L1–L4 only."""
    return await DraftService.create(
        db=db,
        user_id=user.id,
        text=payload.text,
        cefr_level=payload.target_level or user.cefr_level,
        language=payload.language or user.target_language,
        writing_task_id=payload.writing_task_id,
    )


@ai_router.post(
    "/drafts/{draft_id}/submissions",
    response_model=SubmissionResult,
    status_code=status.HTTP_201_CREATED,
)
async def revise_draft(
    draft_id: int, payload: ReviseDraftRequest, user: CurrentUser, db: DbDep
):
    """A Revision of an open Draft. Repairs are settled on the server."""
    return await DraftService.revise(
        db=db, user_id=user.id, draft_id=draft_id, text=payload.text
    )


@ai_router.post(
    "/drafts/{draft_id}/cards/{card_id}/correction",
    response_model=RevealedCorrection,
    status_code=status.HTTP_200_OK,
)
async def reveal_correction(draft_id: int, card_id: int, user: CurrentUser, db: DbDep):
    """L5. Recorded, because fixing a revealed Error earns no Repair."""
    return await DraftService.reveal_correction(
        db=db, user_id=user.id, draft_id=draft_id, card_id=card_id
    )


@ai_router.get(
    "/weaknesses", response_model=list[PatternCode], status_code=status.HTTP_200_OK
)
async def get_user_weaknesses(
    user: CurrentUser,
    db: DbDep,
    language: Language | None = None,
):
    active_lang = language or user.target_language
    return await ai_service.AIService.get_top_weaknesses(
        db=db, user_id=user.id, user_cefr=user.cefr_level, language=active_lang
    )


@ai_router.get(
    "/ledger", response_model=LedgerSummaryResponse, status_code=status.HTTP_200_OK
)
async def get_ledger_summary(
    user: CurrentUser,
    db: DbDep,
    language: Language | None = None,
):
    """Actionable Focus and Stabilizing pattern summary from recent First submissions."""
    active_lang = language or user.target_language
    return await WeaknessService.summary(
        db=db, user_id=user.id, user_cefr=user.cefr_level, language=active_lang
    )


@ai_router.get("/streak", response_model=StreakResponse, status_code=status.HTTP_200_OK)
async def get_streak(user: CurrentUser, db: DbDep):
    """The learner's Streak: weeks with 3+ Practice days (learning plan L13)."""
    return await PracticeService.streak(db=db, user_id=user.id)


@ai_router.post(
    "/writing-tasks",
    response_model=WritingTaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_writing_task(
    payload: CreateWritingTaskRequest, user: CurrentUser, db: DbDep
):
    """Generate and store a Writing Task. A Draft links to it by `id`."""
    return await WritingTaskService.create(
        db=db,
        user_id=user.id,
        cefr_level=payload.target_level or user.cefr_level,
        language=payload.language or user.target_language,
        task_length=payload.length,
        text_type=payload.text_type,
    )
