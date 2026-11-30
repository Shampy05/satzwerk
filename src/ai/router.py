from fastapi import APIRouter, status
from fastapi.responses import HTMLResponse

import src.ai.service as ai_service
from src.ai.constants import CEFRLevel, Language, PatternCode
from src.ai.demo_html import DEMO_HTML
from src.ai.drafts import DraftService
from src.ai.schema import (
    CreateDraftRequest,
    RevealedCorrection,
    ReviseDraftRequest,
    SubmissionResult,
    WritingTask,
)
from src.auth.dependencies import CurrentUser
from src.dependencies import DbDep

ai_router = APIRouter(prefix="/ai", tags=["ai"])


@ai_router.get("/demo", response_class=HTMLResponse)
async def demo_ui():
    return HTMLResponse(content=DEMO_HTML)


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
    "/writing-task",
    response_model=WritingTask,
    status_code=status.HTTP_200_OK,
)
async def get_writing_task(
    user: CurrentUser,
    db: DbDep,
    target_level: CEFRLevel | None = None,
    language: Language | None = None,
):
    cefr_level = target_level or user.cefr_level
    active_lang = language or user.target_language
    return await ai_service.AIService.generate_writing_task(
        db=db,
        user_id=user.id,
        user_cefr=cefr_level,
        language=active_lang,
    )
