from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

import jwt
import pytest
from httpx import AsyncClient, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.dependencies import get_optional_current_user
from src.auth.models import User
from src.auth.security import create_tokens
from src.cache import valkey_client
from src.config import settings


class TestRegistration:
    @patch("src.auth.router.email_service.send_verification_code")
    @pytest.mark.asyncio
    async def test_register_user_success(
        self, mock_email, client: AsyncClient, make_invite
    ):
        payload = {
            "email": "newuser@example.com",
            "username": "newuser123",
            "password": "SecurePassword123",
            "invite_token": await make_invite("newuser@example.com"),
        }

        response = await client.post("/auth/register", json=payload)

        assert response.status_code == 201
        response_json = response.json()
        data = response_json["data"]
        assert data["email"] == payload["email"]
        assert data["is_verified"] == False

        mock_email.assert_called_once()

        call_kwargs = mock_email.call_args.kwargs
        assert call_kwargs["email_to"] == payload["email"]
        assert "code" in call_kwargs

    @pytest.mark.asyncio
    async def test_register_duplicate_user(self, client: AsyncClient, make_invite):
        payload = {
            "email": "duplicate@example.com",
            "username": "duplicate_user",
            "password": "SecurePassword123",
            "invite_token": await make_invite("duplicate@example.com"),
        }

        response1 = await client.post("/auth/register", json=payload)
        assert response1.status_code == 201

        payload["invite_token"] = await make_invite("duplicate@example.com")
        response2 = await client.post("/auth/register", json=payload)

        assert response2.status_code == 409

        error_data = response2.json()

        assert error_data["error"] == "domain_error"
        assert error_data["field"] in ["email", "username"]

    @pytest.mark.parametrize(
        "invalid_payload, expected_failed_field",
        [
            (
                {
                    "email": "not-an-email",
                    "username": "valid-user",
                    "password": "SecurePassword123",
                },
                "email",
            ),
            (
                {
                    "email": "valid@exmaple.com",
                    "username": "valid-user",
                    "password": "short",
                },
                "password",
            ),
        ],
    )
    @pytest.mark.asyncio
    async def test_register_validation_errors(
        self, invalid_payload: dict, expected_failed_field: str, client: AsyncClient
    ):
        response = await client.post("/auth/register", json=invalid_payload)

        assert response.status_code == 422

        error_detail = response.json()["detail"]
        failed_fields = [error["loc"][-1] for error in error_detail]
        assert expected_failed_field in failed_fields


class TestVerifificationCode:
    @pytest.mark.asyncio
    async def test_verify_code_successful(
        self, client: AsyncClient, db_session: AsyncSession, make_invite
    ):
        register_payload = {
            "email": "test_verify@example.com",
            "username": "newuser123",
            "password": "SecurePassword123",
            "invite_token": await make_invite("test_verify@example.com"),
        }

        await client.post("/auth/register", json=register_payload)

        result = await db_session.execute(
            select(User).where(User.email == "test_verify@example.com")
        )
        user = result.scalar_one()

        cache_key = f"email_verification:{user.id}"
        code_bytes = await valkey_client.get(cache_key)

        assert code_bytes is not None, "Verification key was not saved to Valkey"

        actual_code = (
            code_bytes.decode("utf-8") if isinstance(code_bytes, bytes) else code_bytes
        )

        verify_payload = {"identifier": "test_verify@example.com", "code": actual_code}
        response = await client.post("/auth/verify-code", json=verify_payload)

        assert response.status_code == 200

        await db_session.refresh(user)
        assert user.is_verified is True

        deleted_code = await valkey_client.get(cache_key)
        assert deleted_code is None

    @pytest.mark.asyncio
    async def test_verify_code_invalid_code(
        self, client: AsyncClient, db_session: AsyncSession, make_invite
    ):
        await client.post(
            "/auth/register",
            json={
                "email": "badcode@example.com",
                "username": "badcode",
                "password": "SecureCode123",
                "invite_token": await make_invite("badcode@example.com"),
            },
        )

        payload = {"identifier": "badcode@example.com", "code": "000000"}

        response = await client.post("/auth/verify-code", json=payload)

        assert response.status_code == 400

        result = await db_session.execute(
            select(User).where(User.email == "badcode@example.com")
        )
        user = result.scalar_one()
        assert user.is_verified is False


class TestLogin:
    async def test_login_success(self, client: AsyncClient, verified_user: User):
        response = await client.post(
            "/auth/login",
            json={"identifier": verified_user.email, "password": "SecurePassword123!"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_login_unverified_account(
        self, client: AsyncClient, unverified_user: User
    ):
        response = await client.post(
            "/auth/login",
            json={
                "identifier": unverified_user.email,
                "password": "SecurePassword123!",
            },
        )

        assert response.status_code in (401, 403)
        assert (
            response.json()["message"]
            == "Please verify your account before logging in."
        )

    async def test_login_wrong_credentials(
        self, client: AsyncClient, verified_user: User
    ):

        response = await client.post(
            "/auth/login",
            json={
                "identifier": verified_user.email,
                "password": "WrongPassword",
            },
        )

        assert response.status_code == 401


class TestForgotPassword:
    @pytest.mark.asyncio
    async def test_forgot_password_prevents_enumeration(self, client: AsyncClient):
        response = await client.post(
            "/auth/forgot-password", json={"identifier": "ghost@example.com"}
        )

        assert response.status_code == 200
        assert "If an account" in response.json()["message"]

    async def test_reset_link_points_at_public_base_url(
        self, client: AsyncClient, verified_user: User, monkeypatch
    ):
        send = AsyncMock()
        monkeypatch.setattr(
            "src.auth.router.email_service.send_password_reset_email", send
        )
        monkeypatch.setattr(settings, "PUBLIC_BASE_URL", "https://api.satzwerk.app/")

        await client.post(
            "/auth/forgot-password", json={"identifier": verified_user.email}
        )

        (key,) = await valkey_client.keys("password_reset:*")
        key = key.decode() if isinstance(key, bytes) else key
        token = key.split(":", 1)[1]
        assert send.call_args.kwargs["link"] == (
            f"https://api.satzwerk.app/auth/reset-password?token={token}"
        )

    async def test_reset_page_is_served_without_leaking_the_token(
        self, client: AsyncClient
    ):
        response = await client.get("/auth/reset-password?token=abc")

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert response.headers["referrer-policy"] == "no-referrer"
        assert response.headers["cache-control"] == "no-store"
        assert "<script src" not in response.text
        assert "/auth/reset-password" in response.text

    @pytest.mark.asyncio
    async def test_full_password_reset_flow(
        self, client: AsyncClient, verified_user: User
    ):
        forgot_res = await client.post(
            "/auth/forgot-password", json={"identifier": verified_user.email}
        )
        assert forgot_res.status_code == 200

        keys = await valkey_client.keys("password_reset:*")
        assert len(keys) == 1
        reset_key = keys[0].decode("utf-8") if isinstance(keys[0], bytes) else keys[0]
        token = reset_key.split(":")[1]

        reset_res = await client.post(
            "/auth/reset-password",
            json={"token": token, "new_password": "BrandNewPassword!"},
        )

        assert reset_res.status_code == 200

        token_exists = await valkey_client.exists(reset_key)
        assert not token_exists

        old_login = await client.post(
            "/auth/login",
            json={"identifier": verified_user.email, "password": "SecurePassword123!"},
        )
        assert old_login.status_code == 401

        new_login = await client.post(
            "/auth/login",
            json={"identifier": verified_user.email, "password": "BrandNewPassword!"},
        )
        assert new_login.status_code == 200
        assert "access_token" in new_login.json()


class TestRefresh:
    @pytest.mark.asyncio
    async def test_refresh_returns_usable_token_pair(
        self, client: AsyncClient, verified_user: User
    ):
        _, refresh_token = create_tokens(subject=verified_user.id)

        response = await client.post(
            "/auth/refresh", json={"refresh_token": refresh_token}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["token_type"] == "bearer"
        assert data["refresh_token"]

        weaknesses = await client.get(
            "/ai/weaknesses",
            headers={"Authorization": f"Bearer {data['access_token']}"},
        )
        assert weaknesses.status_code == 200

    @pytest.mark.asyncio
    async def test_refresh_rejects_access_token(
        self, client: AsyncClient, verified_user: User
    ):
        access_token, _ = create_tokens(subject=verified_user.id)

        response = await client.post(
            "/auth/refresh", json={"refresh_token": access_token}
        )

        assert response.status_code == 401


def _token(payload: dict, key: str = settings.SECRET_KEY) -> str:
    return jwt.encode(payload, key, algorithm=settings.ALGORITHM)


def _in(minutes: int) -> datetime:
    return datetime.now(UTC) + timedelta(minutes=minutes)


class TestAccessToken:
    async def _me(self, client: AsyncClient, token: str) -> Response:
        return await client.get(
            "/auth/me", headers={"Authorization": f"Bearer {token}"}
        )

    async def test_a_valid_access_token_is_accepted(
        self, client: AsyncClient, verified_user: User
    ):
        access_token, _ = create_tokens(subject=verified_user.id)
        assert (await self._me(client, access_token)).status_code == 200

    async def test_an_expired_token_asks_to_log_in_again(
        self, client: AsyncClient, verified_user: User
    ):
        token = _token({"sub": str(verified_user.id), "exp": _in(-1), "type": "access"})

        response = await self._me(client, token)

        assert response.status_code == 401
        assert response.json()["message"] == "Token has expired. Please log in again."

    @pytest.mark.parametrize(
        "token",
        [
            "not-a-jwt",
            _token({"sub": "1", "exp": _in(5), "type": "access"}, key="x" * 32),
            _token({"exp": _in(5), "type": "access"}),
        ],
        ids=["malformed", "wrong-key", "no-subject"],
    )
    async def test_a_token_the_server_did_not_issue_is_rejected(
        self, client: AsyncClient, verified_user: User, token: str
    ):
        assert (await self._me(client, token)).status_code == 401

    async def test_a_token_for_a_deleted_user_is_rejected(
        self, client: AsyncClient, db_session: AsyncSession, verified_user: User
    ):
        access_token, _ = create_tokens(subject=verified_user.id)
        await db_session.delete(verified_user)
        await db_session.commit()

        assert (await self._me(client, access_token)).status_code == 401

    async def test_a_refresh_token_is_not_an_access_token(
        self, client: AsyncClient, verified_user: User
    ):
        _, refresh_token = create_tokens(subject=verified_user.id)
        assert (await self._me(client, refresh_token)).status_code == 401


@patch("src.auth.router.email_service.send_verification_code")
class TestResendCode:
    async def _resend(self, client: AsyncClient, identifier: str) -> Response:
        return await client.post("/auth/resend-code", json={"identifier": identifier})

    async def test_resending_stores_a_new_code_and_emails_it(
        self, mock_email, client: AsyncClient, unverified_user: User
    ):
        response = await self._resend(client, unverified_user.email)

        assert response.status_code == 200
        code = await valkey_client.get(f"email_verification:{unverified_user.id}")
        assert code is not None
        mock_email.assert_called_once_with(email_to=unverified_user.email, code=code)

    async def test_a_second_resend_within_the_cooldown_is_rate_limited(
        self, mock_email, client: AsyncClient, unverified_user: User
    ):
        await self._resend(client, unverified_user.email)
        response = await self._resend(client, unverified_user.username)

        assert response.status_code == 429
        assert mock_email.call_count == 1

    async def test_a_verified_account_gets_no_code(
        self, mock_email, client: AsyncClient, verified_user: User
    ):
        response = await self._resend(client, verified_user.email)

        assert response.status_code == 400
        assert await valkey_client.get(f"email_verification:{verified_user.id}") is None
        mock_email.assert_not_called()

    async def test_an_unknown_identifier_gets_no_code(
        self, mock_email, client: AsyncClient, db_session: AsyncSession
    ):
        response = await self._resend(client, "nobody@example.com")

        assert response.status_code == 400
        mock_email.assert_not_called()


@pytest.mark.asyncio
class TestGetOptionalCurrentUserDirect:
    async def test_none_token_returns_none(self, db_session: AsyncSession):
        result = await get_optional_current_user(token=None, db=db_session)
        assert result is None
