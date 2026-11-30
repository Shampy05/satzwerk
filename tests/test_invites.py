from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.models import Invite, User
from src.auth.security import create_tokens
from src.auth.service import create_invite
from src.config import settings

# The `make_invite` fixture in conftest.py: returns the plaintext token.
MakeInvite = Callable[..., Awaitable[str]]


@pytest.fixture(autouse=True)
def no_email(monkeypatch):
    monkeypatch.setattr(
        "src.auth.router.email_service.send_verification_code", AsyncMock()
    )


def registration(
    token: str, email: str = "learner@example.com", username: str = "learner"
):
    return {
        "email": email,
        "username": username,
        "password": "SecurePassword123",
        "invite_token": token,
    }


async def user_count(db: AsyncSession) -> int:
    return (await db.execute(select(func.count()).select_from(User))).scalar_one()


class TestInviteOnlyRegistration:
    async def test_valid_invite_registers_and_is_used_up(
        self, client: AsyncClient, db_session: AsyncSession, make_invite: MakeInvite
    ):
        token = await make_invite()

        response = await client.post("/auth/register", json=registration(token))

        assert response.status_code == 201
        invite = (await db_session.execute(select(Invite))).scalar_one()
        await db_session.refresh(invite)
        assert invite.used_at is not None

    async def test_invite_email_matches_case_insensitively(
        self, client: AsyncClient, make_invite: MakeInvite
    ):
        token = await make_invite("learner@example.com")

        response = await client.post(
            "/auth/register", json=registration(token, email="Learner@Example.com")
        )

        assert response.status_code == 201

    async def test_registration_without_invite_is_rejected(self, client: AsyncClient):
        payload = registration("x")
        del payload["invite_token"]

        response = await client.post("/auth/register", json=payload)

        assert response.status_code == 422

    @pytest.mark.parametrize(
        "kind", ["unknown", "expired", "revoked", "used", "other_email"]
    )
    async def test_unusable_invite_is_rejected(
        self,
        kind: str,
        client: AsyncClient,
        db_session: AsyncSession,
        make_invite: MakeInvite,
    ):
        if kind == "unknown":
            token = "no-such-invite"
        elif kind == "expired":
            token = await make_invite(
                expires_at=datetime.now(UTC) - timedelta(minutes=1)
            )
        elif kind == "revoked":
            token = await make_invite(revoked=True)
        elif kind == "other_email":
            token = await make_invite("someone-else@example.com")
        else:
            token = await make_invite()
            first = await client.post(
                "/auth/register", json=registration(token, username="first")
            )
            assert first.status_code == 201
        users_before = await user_count(db_session)

        response = await client.post(
            "/auth/register",
            json=registration(token, email="learner2@example.com", username="second")
            if kind == "used"
            else registration(token),
        )

        assert response.status_code == 403
        assert response.json()["field"] == "invite_token"
        assert await user_count(db_session) == users_before

    async def test_other_email_message_does_not_reveal_the_invited_address(
        self, client: AsyncClient, make_invite: MakeInvite
    ):
        token = await make_invite("secret-person@example.com")

        response = await client.post("/auth/register", json=registration(token))

        assert "secret-person" not in response.text

    async def test_duplicate_account_leaves_the_invite_unused(
        self,
        client: AsyncClient,
        db_session: AsyncSession,
        make_invite: MakeInvite,
        admin: User,
    ):
        token = await make_invite(admin.email)

        response = await client.post(
            "/auth/register", json=registration(token, email=admin.email)
        )

        assert response.status_code == 409
        invite = (await db_session.execute(select(Invite))).scalar_one()
        await db_session.refresh(invite)
        assert invite.used_at is None


class TestShellInvite:
    async def test_an_invite_made_without_an_admin_registers_the_first_account(
        self, client: AsyncClient, db_session: AsyncSession, monkeypatch
    ):
        # On a fresh database no admin exists yet, so the first account's
        # Invite comes from the trusted shell (`src.auth.cli create-invite`).
        monkeypatch.setattr(settings, "PUBLIC_BASE_URL", "https://satzwerk.example")
        invite, token, link = await create_invite(
            db_session, "Founder@Example.com", created_by=None, expires_in_days=7
        )

        assert invite.created_by is None
        assert invite.email == "founder@example.com"
        assert link == f"https://satzwerk.example/ai/demo?invite={token}"
        response = await client.post(
            "/auth/register",
            json=registration(token, email="founder@example.com", username="founder"),
        )
        assert response.status_code == 201


class TestCreateInviteLink:
    async def test_response_carries_a_sign_up_link(
        self, client: AsyncClient, admin: User, monkeypatch
    ):
        monkeypatch.setattr(settings, "PUBLIC_BASE_URL", "https://satzwerk.example/")
        access, _ = create_tokens(subject=admin.id)

        response = await client.post(
            "/auth/invites",
            json={"email": "learner@example.com"},
            headers={"Authorization": f"Bearer {access}"},
        )

        assert response.status_code == 201
        body = response.json()
        assert (
            body["link"] == f"https://satzwerk.example/ai/demo?invite={body['token']}"
        )


class TestMe:
    async def test_returns_the_signed_in_account(
        self, client: AsyncClient, verified_user: User
    ):
        access, _ = create_tokens(subject=verified_user.id)

        response = await client.get(
            "/auth/me", headers={"Authorization": f"Bearer {access}"}
        )

        assert response.status_code == 200
        assert response.json() == {
            "id": verified_user.id,
            "username": verified_user.username,
            "email": verified_user.email,
            "role": "user",
        }

    async def test_requires_a_token(self, client: AsyncClient):
        response = await client.get("/auth/me")

        assert response.status_code in (401, 403)


class TestInviteLanding:
    async def test_demo_page_keeps_the_invite_token_out_of_referers(
        self, client: AsyncClient
    ):
        response = await client.get("/ai/demo?invite=abc")

        assert response.status_code == 200
        assert response.headers["referrer-policy"] == "no-referrer"
