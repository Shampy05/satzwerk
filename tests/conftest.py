import asyncio
import hashlib
import os
import secrets
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

for _var in (
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
    "SENTRY_DSN",
):
    os.environ[_var] = ""
for _var in (
    "LANGSMITH_TRACING",
    "LANGSMITH_TRACING_V2",
    "LANGCHAIN_TRACING",
    "LANGCHAIN_TRACING_V2",
):
    os.environ[_var] = "false"
os.environ["BCRYPT_ROUNDS"] = "4"

import pytest
import valkey.asyncio as valkey
from httpx import ASGITransport, AsyncClient
from hypothesis import settings as hypothesis_settings
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from src.auth.models import Invite, User
from src.auth.security import hash_password
from src.config import settings
from src.database import Base, get_db
from src.main import app

hypothesis_settings.register_profile("satzwerk", deadline=None)
hypothesis_settings.load_profile("satzwerk")

valkey_client = valkey.Redis.from_url(settings.VALKEY_URL)

engine = (
    create_async_engine(settings.TEST_DATABASE_URL, echo=False, poolclass=NullPool)
    if settings.TEST_DATABASE_URL
    else None
)
TestingSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False, autoflush=False
)


_DB_FIXTURES = {"db_session", "client", "verified_user", "unverified_user"}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if _DB_FIXTURES & set(getattr(item, "fixturenames", ())):
            item.add_marker(pytest.mark.service)


@pytest.fixture(autouse=True)
def outbox(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    """Every email goes here instead of to an SMTP server."""
    send = AsyncMock()
    monkeypatch.setattr("src.auth.email.aiosmtplib.send", send)
    return send


_schema_ready = False


async def _create_schema() -> None:
    """Builds the tables once per run, from scratch in case a crashed run left some."""
    global _schema_ready
    if _schema_ready:
        return
    if engine is None:
        pytest.fail("Set TEST_DATABASE_URL to run tests that use the database.")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    _schema_ready = True


@pytest.fixture(scope="session", autouse=True)
async def drop_schema():
    yield
    if _schema_ready and engine is not None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(autouse=True)
async def setup_database(request: pytest.FixtureRequest):
    if not (_DB_FIXTURES & set(request.fixturenames)):
        yield
        return

    await _create_schema()
    yield

    assert engine is not None
    tables = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture(autouse=True)
async def setup_cache(request: pytest.FixtureRequest):
    if not (_DB_FIXTURES & set(request.fixturenames)):
        yield ()
        return

    await valkey_client.flushdb()
    yield ()
    await valkey_client.flushdb()


@pytest.fixture
async def db_session():
    async with TestingSessionLocal() as session:
        yield session


@pytest.fixture
async def client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def unverified_user(db_session: AsyncSession) -> User:
    hashed_pw = await asyncio.to_thread(hash_password, "SecurePassword123!")
    user = User(
        email="unverified@example.com",
        username="unverified",
        hashed_password=hashed_pw,
        is_verified=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def verified_user(db_session: AsyncSession) -> User:
    hashed_pw = await asyncio.to_thread(hash_password, "SecurePassword123!")
    user = User(
        email="verified@example.com",
        username="verified",
        hashed_password=hashed_pw,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def admin(db_session: AsyncSession) -> User:
    user = User(
        email="admin@example.com",
        username="admin",
        hashed_password="not-used",
        is_verified=True,
        role="admin",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
def make_invite(db_session: AsyncSession, admin: User) -> Callable[..., Awaitable[str]]:
    async def make(
        email: str = "learner@example.com",
        *,
        expires_at: datetime | None = None,
        revoked: bool = False,
    ) -> str:
        token = secrets.token_urlsafe(16)
        db_session.add(
            Invite(
                email=email,
                token_hash=hashlib.sha256(token.encode()).hexdigest(),
                created_by=admin.id,
                expires_at=expires_at or datetime.now(UTC) + timedelta(days=7),
                revoked_at=datetime.now(UTC) if revoked else None,
            )
        )
        await db_session.commit()
        return token

    return make
