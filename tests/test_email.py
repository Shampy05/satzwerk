from email.message import EmailMessage
from unittest.mock import AsyncMock

import pytest

from src.auth.email import email_service
from src.config import Settings, settings


@pytest.mark.parametrize(
    ("security", "use_tls", "start_tls"),
    [("none", False, False), ("starttls", False, True), ("tls", True, False)],
)
@pytest.mark.parametrize(
    "send",
    [
        lambda: email_service.send_verification_code("a@example.com", "123456"),
        lambda: email_service.send_password_reset_email("a@example.com", "https://x"),
    ],
    ids=["verification", "password_reset"],
)
async def test_smtp_security_sets_tls_flags(
    monkeypatch, send, security, use_tls, start_tls
):
    smtp_send = AsyncMock()
    monkeypatch.setattr("src.auth.email.aiosmtplib.send", smtp_send)
    monkeypatch.setattr(settings, "SMTP_SECURITY", security)

    await send()

    message, *_ = smtp_send.call_args.args
    assert isinstance(message, EmailMessage)
    # start_tls must be explicit: left as None, aiosmtplib upgrades whenever
    # the server offers STARTTLS, so "none" would not mean none.
    assert smtp_send.call_args.kwargs["use_tls"] is use_tls
    assert smtp_send.call_args.kwargs["start_tls"] is start_tls


def test_smtp_security_defaults_to_none_for_local_mailpit(monkeypatch):
    monkeypatch.delenv("SMTP_SECURITY", raising=False)
    defaults = Settings(
        _env_file=None,  # pyright: ignore[reportCallIssue]
        DATABASE_URL="postgresql+asyncpg://user:pw@db:5432/satzwerk",  # pyright: ignore[reportArgumentType]
        SECRET_KEY="test",
    )
    assert defaults.SMTP_SECURITY == "none"
