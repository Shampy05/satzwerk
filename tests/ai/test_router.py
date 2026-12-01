from datetime import UTC, datetime, timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import ANALYZER_VERSION, CEFRLevel, Language, PatternCode
from src.ai.models import FirstSubmissionStats
from src.auth.models import User
from src.auth.security import create_tokens


async def add_stats(
    db: AsyncSession,
    user: User,
    language: Language,
    error_counts: dict[PatternCode, int],
    *,
    days_ago: int = 0,
) -> None:
    db.add(
        FirstSubmissionStats(
            user_id=user.id,
            language=language,
            cefr_level=user.cefr_level,
            submitted_at=datetime.now(UTC) - timedelta(days=days_ago),
            word_count=40,
            error_counts={code.value: count for code, count in error_counts.items()},
            analyzer_version=ANALYZER_VERSION,
            answers_writing_task=False,
            degraded=False,
        )
    )
    await db.commit()


@pytest.mark.asyncio
class TestErrorLedger:
    async def test_first_submission_stats_power_weaknesses_endpoint(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        verified_user.cefr_level = CEFRLevel.B1
        await db_session.commit()

        await add_stats(
            db_session,
            verified_user,
            Language.DE,
            {PatternCode.KAS_GEN: 2, PatternCode.WORTW: 1, PatternCode.WO_V2: 2},
        )

        access_token, _ = create_tokens(subject=verified_user.id)
        response = await client.get(
            "/ai/weaknesses",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert response.status_code == 200
        assert response.json() == ["WO-V2", "KAS-GEN"]

    async def test_french_error_ledger_isolation_and_router(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        verified_user.cefr_level = CEFRLevel.B1
        await db_session.commit()

        await add_stats(
            db_session, verified_user, Language.DE, {PatternCode.KAS_PREP: 1}
        )
        await add_stats(
            db_session,
            verified_user,
            Language.FR,
            {PatternCode.FR_PREP: 1, PatternCode.FR_AUX: 1},
        )

        access_token, _ = create_tokens(subject=verified_user.id)

        res_de = await client.get(
            "/ai/weaknesses?language=de",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert res_de.status_code == 200
        assert res_de.json() == ["KAS-PREP"]

        res_fr = await client.get(
            "/ai/weaknesses?language=fr",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert res_fr.status_code == 200
        assert set(res_fr.json()) == {"FR-PREP", "FR-AUX"}

        ledger_fr = await client.get(
            "/ai/ledger?language=fr",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert ledger_fr.status_code == 200
        assert ledger_fr.json()["language"] == "fr"
        assert {item["pattern_code"] for item in ledger_fr.json()["focus"]} == {
            "FR-PREP",
            "FR-AUX",
        }
