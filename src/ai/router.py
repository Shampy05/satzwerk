from fastapi import APIRouter, status
from fastapi.responses import HTMLResponse

import src.ai.service as ai_service
from src.ai.constants import CEFRLevel, Language, PatternCode
from src.ai.demo_html import DEMO_HTML
from src.ai.schema import (
    AnalyzeDraftRequest,
    LearnerProfile,
    LocatedAnalysis,
    WritingTask,
)
from src.auth.dependencies import CurrentUser
from src.dependencies import DbDep

ai_router = APIRouter(prefix="/ai", tags=["ai"])


@ai_router.get("/demo", response_class=HTMLResponse)
async def demo_ui():
    return HTMLResponse(content=DEMO_HTML)


@ai_router.post(
    "/analyze-draft",
    response_model=LocatedAnalysis,
    status_code=status.HTTP_200_OK,
)
async def analyze_draft(payload: AnalyzeDraftRequest, user: CurrentUser, db: DbDep):
    cefr_level = payload.target_level or user.cefr_level
    language = payload.language or user.target_language
    learner = LearnerProfile(user_id=user.id, cefr_level=cefr_level, language=language)
    return await ai_service.AIService.analyze_draft(
        draft=payload.draft,
        learner=learner,
        db=db,
        is_revision=payload.is_revision,
        repaired_patterns=payload.repaired_patterns,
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
