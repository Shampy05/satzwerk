import asyncio
import hashlib
import os
import secrets
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

# Tests must not ship telemetry or errors anywhere. Env vars beat .env in
# pydantic-settings, and this runs before src.config is first imported.
for _var in (
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
    "SENTRY_DSN",
):
    os.environ[_var] = ""

import pytest
import valkey.asyncio as valkey
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from src.auth.models import Invite, User
from src.auth.security import hash_password
from src.config import settings
from src.database import Base, get_db
from src.main import app

valkey_client = valkey.Redis.from_url(settings.VALKEY_URL)

# Optional in Settings (production has none), so tests that need the database
# fail loudly below instead of quietly skipping.
engine = (
    create_async_engine(settings.TEST_DATABASE_URL, echo=False, poolclass=NullPool)
    if settings.TEST_DATABASE_URL
    else None
)
TestingSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False, autoflush=False
)


_DB_FIXTURES = {"db_session", "client", "verified_user", "unverified_user"}


@pytest.fixture(autouse=True)
async def setup_database(request: pytest.FixtureRequest):
    if not (_DB_FIXTURES & set(request.fixturenames)):
        yield
        return

    if engine is None:
        pytest.fail("Set TEST_DATABASE_URL to run tests that use the database.")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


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
