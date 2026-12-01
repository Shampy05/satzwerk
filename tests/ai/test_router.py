import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import CEFRLevel, PatternCode
from src.ai.service import AIService
from src.auth.models import User
from src.auth.security import create_tokens


@pytest.mark.asyncio
class TestErrorLedger:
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

    async def test_french_error_ledger_isolation_and_router(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        verified_user.cefr_level = CEFRLevel.B1
        await db_session.commit()

        await AIService.record_user_error(
            db_session,
            verified_user.id,
            [PatternCode.KAS_PREP, PatternCode.FR_PREP, PatternCode.FR_AUX],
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
