from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import CEFRLevel, PatternCode
from src.ai.schema import Analysis, Card, WritingTask
from src.ai.service import AIService
from src.auth.dependencies import get_optional_current_user
from src.auth.models import User
from src.auth.security import create_tokens


@pytest.mark.asyncio
class TestGetOptionalCurrentUserDirect:
    async def test_none_token_returns_none(self, db_session: AsyncSession):
        result = await get_optional_current_user(token=None, db=db_session)
        assert result is None


@pytest.mark.asyncio
class TestErrorLedgerAndPrompts:
    async def test_ledger_upsert_and_weaknesses_endpoint(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        verified_user.cefr_level = CEFRLevel.B1
        await db_session.commit()

        await AIService.record_user_error(
            db_session,
            verified_user.id,
            [PatternCode.KAS_GEN, PatternCode.KAS_GEN, PatternCode.WORTW],
        )
        await AIService.record_user_error(
            db_session, verified_user.id, [PatternCode.WO_V2, PatternCode.WO_V2]
        )

        access_token, _ = create_tokens(subject=verified_user.id)
        response = await client.get(
            "/ai/weaknesses",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert response.status_code == 200
        assert response.json() == ["WO-V2", "KAS-GEN"]

    @patch("src.ai.service.structured_writing_task_llm")
    async def test_writing_task_endpoint(
        self,
        mock_prompt_llm: AsyncMock,
        client: AsyncClient,
        db_session: AsyncSession,
        verified_user: User,
    ):
        verified_user.cefr_level = CEFRLevel.B1
        await db_session.commit()

        await AIService.record_user_error(
            db_session, verified_user.id, [PatternCode.KAS_PREP]
        )

        mock_prompt_llm.ainvoke = AsyncMock(
            return_value=WritingTask(
                scenario="Tell a detective in 2 sentences why you went to the station at 3 AM using 'zu' or 'mit'.",
                target_patterns=[PatternCode.KAS_PREP],
            )
        )

        access_token, _ = create_tokens(subject=verified_user.id)
        response = await client.get(
            "/ai/writing-task",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["target_patterns"] == ["KAS-PREP"]
        assert "detective" in data["scenario"]
        mock_prompt_llm.ainvoke.assert_called_once()

    @patch("src.ai.service.graph")
    async def test_analyze_text_is_served_from_the_valkey_cache(
        self, mock_graph: AsyncMock, db_session: AsyncSession
    ):
        card = Card(
            quote="zu den Bahnhof",
            pattern_code=PatternCode.KAS_PREP,
            explanation="This preposition requires the dative case.",
            correction="zum Bahnhof",
        )
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "draft": "Ich gehe zu den Bahnhof.",
                "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
                "is_valid": True,
                "critique": "",
                "iterations": 1,
            }
        )

        first = await AIService.analyze_text(
            "Ich gehe zu den Bahnhof.", cefr_level=CEFRLevel.B1
        )
        second = await AIService.analyze_text(
            "Ich gehe zu den Bahnhof.", cefr_level=CEFRLevel.B1
        )

        assert first == second
        assert len(second.cards) == 1
        assert mock_graph.ainvoke.call_count == 1  # second call hit Valkey

    @patch("src.ai.service.graph")
    async def test_analyze_text_clean_draft_with_confirmed_hypothesis(
        self, mock_graph: AsyncMock, db_session: AsyncSession
    ):
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "draft": "Ich helfe ?dem Mann?.",
                "analysis": Analysis(cards=[], confirmed_hypotheses=["dem Mann"]),
                "is_valid": True,
                "critique": "",
                "iterations": 1,
            }
        )

        res = await AIService.analyze_text("Ich helfe ?dem Mann?.", CEFRLevel.B1)
        assert res.cards == []
        assert res.confirmed_hypotheses == ["dem Mann"]

    async def test_french_error_ledger_isolation_and_router(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        verified_user.cefr_level = CEFRLevel.B1
        await db_session.commit()

        # Record both German and French errors for the same user
        await AIService.record_user_error(
            db_session,
            verified_user.id,
            [PatternCode.KAS_PREP, PatternCode.FR_PREP, PatternCode.FR_AUX],
        )

        access_token, _ = create_tokens(subject=verified_user.id)

        # Query German weaknesses -> only German codes
        res_de = await client.get(
            "/ai/weaknesses?language=de",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert res_de.status_code == 200
        assert res_de.json() == ["KAS-PREP"]

        # Query French weaknesses -> only French codes
        res_fr = await client.get(
            "/ai/weaknesses?language=fr",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert res_fr.status_code == 200
        assert set(res_fr.json()) == {"FR-PREP", "FR-AUX"}
