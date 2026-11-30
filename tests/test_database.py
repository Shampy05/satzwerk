from src.config import Settings, settings
from src.database import engine


def test_engine_pool_uses_configured_limits():
    assert engine.pool.size() == settings.DB_POOL_SIZE  # pyright: ignore[reportAttributeAccessIssue]
    assert engine.pool._max_overflow == settings.DB_MAX_OVERFLOW  # pyright: ignore[reportAttributeAccessIssue]


def test_pool_defaults_fit_a_shared_small_postgres(monkeypatch):
    for var in ("DB_POOL_SIZE", "DB_MAX_OVERFLOW"):
        monkeypatch.delenv(var, raising=False)
    defaults = Settings(
        _env_file=None,  # pyright: ignore[reportCallIssue]
        DATABASE_URL="postgresql+asyncpg://user:pw@db:5432/satzwerk",  # pyright: ignore[reportArgumentType]
        SECRET_KEY="test",
    )
    # D13: 5 per instance × 2 instances stays under db-f1-micro's ~25 connections.
    assert (defaults.DB_POOL_SIZE, defaults.DB_MAX_OVERFLOW) == (5, 0)
