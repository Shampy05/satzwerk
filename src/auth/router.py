import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from fastapi import APIRouter, BackgroundTasks, status
from fastapi.responses import HTMLResponse

import src.auth.service as auth_service
from src.auth.dependencies import CurrentAdmin
from src.auth.email import email_service
from src.auth.exceptions import InvalidTokenException
from src.auth.models import Invite, User
from src.auth.reset_page import RESET_PASSWORD_HTML
from src.auth.schema import (
    CreateInvitePayload,
    ForgotPasswordPayload,
    InviteResponse,
    LoginPayload,
    RefreshPayload,
    RegistrationData,
    RegistrationResponse,
    ResendCodePayload,
    ResetPasswordPayload,
    RevokeInviteResponse,
    TokenResponse,
    UserRegister,
    VerifyCodeRequest,
    VerifyCodeResponse,
)
from src.auth.security import create_tokens, verify_refresh_tokens
from src.config import settings
from src.dependencies import DbDep
from src.exceptions import AppException

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post(
    "/invites", response_model=InviteResponse, status_code=status.HTTP_201_CREATED
)
async def create_invite(payload: CreateInvitePayload, admin: CurrentAdmin, db: DbDep):
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC) + timedelta(days=payload.expires_in_days)
    invite = Invite(
        email=str(payload.email).lower(),
        token_hash=hashlib.sha256(token.encode()).hexdigest(),
        created_by=admin.id,
        expires_at=expires_at,
    )
    db.add(invite)
    await db.commit()
    await db.refresh(invite)
    return InviteResponse(
        id=invite.id, email=invite.email, token=token, expires_at=invite.expires_at
    )


@auth_router.delete("/invites/{invite_id}", response_model=RevokeInviteResponse)
async def revoke_invite(invite_id: int, admin: CurrentAdmin, db: DbDep):
    invite = await db.get(Invite, invite_id)
    if invite is None or invite.revoked_at is not None:
        raise AppException(
            "Invite not found or already revoked.",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    invite.revoked_at = datetime.now(UTC)
    await db.commit()
    return RevokeInviteResponse(message="Invite revoked.")


@auth_router.post(
    "/register",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_data: UserRegister, background_tasks: BackgroundTasks, db: DbDep
):
    user, verification_code = await auth_service.register_user(db, user_data)

    background_tasks.add_task(
        email_service.send_verification_code,
        email_to=user_data.email,
        code=verification_code,
    )

    return RegistrationResponse(
        message="Verification code sent to your email",
        data=RegistrationData.model_validate(user),
    )


@auth_router.post(
    "/verify-code",
    response_model=VerifyCodeResponse,
    status_code=status.HTTP_200_OK,
)
async def verify_code(payload: VerifyCodeRequest, db: DbDep):
    await auth_service.verify_user_email(db, payload.identifier, payload.code)

    return VerifyCodeResponse(message="Account successfully verified.")


@auth_router.post(
    "/resend-code", response_model=VerifyCodeResponse, status_code=status.HTTP_200_OK
)
async def resend_code(
    payload: ResendCodePayload, background_tasks: BackgroundTasks, db: DbDep
):
    user, code = await auth_service.resend_verification_code(db, payload.identifier)

    background_tasks.add_task(
        email_service.send_verification_code, email_to=user.email, code=code
    )

    return VerifyCodeResponse(message="A new verification code has been sent.")


@auth_router.post("/login", response_model=TokenResponse)
async def login(payload: LoginPayload, db: DbDep):
    user = await auth_service.authenticate_user(
        db=db, identifier=payload.identifier, password=payload.password
    )

    access_token, refresh_token = create_tokens(subject=user.id)

    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@auth_router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshPayload, db: DbDep):
    user_id = verify_refresh_tokens(payload.refresh_token)

    user = await db.get(User, int(user_id))
    if not user:
        raise InvalidTokenException("User no longer exists.")

    access_token, refresh_token = create_tokens(subject=user.id)

    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@auth_router.post(
    "/forgot-password",
    response_model=VerifyCodeResponse,
    status_code=status.HTTP_200_OK,
)
async def forgot_password(
    payload: ForgotPasswordPayload, background_tasks: BackgroundTasks, db: DbDep
):
    user, token = await auth_service.request_password_reset(db, payload.identifier)

    if user and token:
        reset_link = (
            f"{settings.PUBLIC_BASE_URL.rstrip('/')}/auth/reset-password?"
            + urlencode({"token": token})
        )

        background_tasks.add_task(
            email_service.send_password_reset_email,
            email_to=user.email,
            link=reset_link,
        )

    return VerifyCodeResponse(
        message="If an account with that identifier exists, a password link has been sent."
    )


@auth_router.get(
    "/reset-password", response_class=HTMLResponse, include_in_schema=False
)
async def reset_password_page():
    # The token is in this page's URL: keep it out of Referer headers and caches.
    return HTMLResponse(
        RESET_PASSWORD_HTML,
        headers={"Referrer-Policy": "no-referrer", "Cache-Control": "no-store"},
    )


@auth_router.post(
    "/reset-password", response_model=VerifyCodeResponse, status_code=status.HTTP_200_OK
)
async def reset_password(payload: ResetPasswordPayload, db: DbDep):
    await auth_service.reset_password(db, payload.token, payload.new_password)

    return VerifyCodeResponse(
        message="Your password has been successfully reset. You can now log in."
    )
