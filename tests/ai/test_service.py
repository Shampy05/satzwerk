"""AIService.analyze_text: the Valkey cache, Degraded analyses and failures (ADR 0008)."""

from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import ANALYZER_VERSION, CEFRLevel, PatternCode
from src.ai.exceptions import CardGenerationFailedException
from src.ai.schema import Analysis, Card
from src.ai.service import AIService


class TestAnalyzeText:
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
                "critiques": [],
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
        assert len(second.analysis.cards) == 1
        assert mock_graph.ainvoke.call_count == 1

    @patch("src.ai.service.graph")
    async def test_an_analyzer_version_bump_skips_the_old_cache(
        self, mock_graph: AsyncMock, db_session: AsyncSession
    ):
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "analysis": Analysis(cards=[], confirmed_hypotheses=[]),
                "is_valid": True,
                "iterations": 1,
            }
        )

        await AIService.analyze_text("Ich gehe.", cefr_level=CEFRLevel.B1)
        with patch("src.ai.service.ANALYZER_VERSION", ANALYZER_VERSION + 1):
            await AIService.analyze_text("Ich gehe.", cefr_level=CEFRLevel.B1)

        assert mock_graph.ainvoke.call_count == 2

    @patch("src.ai.service.graph")
    async def test_analyze_text_clean_draft_with_confirmed_hypothesis(
        self, mock_graph: AsyncMock, db_session: AsyncSession
    ):
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "draft": "Ich helfe ?dem Mann?.",
                "analysis": Analysis(cards=[], confirmed_hypotheses=["dem Mann"]),
                "is_valid": True,
                "critiques": [],
                "iterations": 1,
            }
        )

        res = await AIService.analyze_text("Ich helfe ?dem Mann?.", CEFRLevel.B1)
        assert res.analysis.cards == []
        assert res.analysis.confirmed_hypotheses == ["dem Mann"]

    @patch("src.ai.service.graph")
    async def test_a_degraded_analysis_is_served_but_not_cached(
        self, mock_graph: AsyncMock, db_session: AsyncSession
    ):
        fallback = Analysis(cards=[], confirmed_hypotheses=[])
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "analysis": Analysis(cards=[], confirmed_hypotheses=[]),
                "is_valid": False,
                "critiques": [],
                "iterations": 3,
                "fallback": fallback,
            }
        )

        first = await AIService.analyze_text("Ich gehe.", cefr_level=CEFRLevel.B1)
        await AIService.analyze_text("Ich gehe.", cefr_level=CEFRLevel.B1)

        assert first.degraded is True
        assert first.analysis == fallback
        assert mock_graph.ainvoke.call_count == 2

    @patch("src.ai.service.graph")
    async def test_no_result_passing_the_exact_checks_is_a_failure(
        self, mock_graph: AsyncMock, db_session: AsyncSession
    ):
        mock_graph.ainvoke = AsyncMock(
            return_value={
                "analysis": Analysis(cards=[], confirmed_hypotheses=[]),
                "is_valid": False,
                "critiques": [],
                "iterations": 3,
                "fallback": None,
            }
        )

        with pytest.raises(CardGenerationFailedException):
            await AIService.analyze_text("Ich gehe.", cefr_level=CEFRLevel.B1)
