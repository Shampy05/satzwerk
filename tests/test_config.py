from src.config import Settings


def test_settings_start_without_test_database_url(monkeypatch):
    # Production has no test database; Settings must not demand one.
    monkeypatch.delenv("TEST_DATABASE_URL", raising=False)
    settings = Settings(
        _env_file=None,  # pyright: ignore[reportCallIssue]
        DATABASE_URL="postgresql+asyncpg://user:pw@db:5432/satzwerk",  # pyright: ignore[reportArgumentType]
        SECRET_KEY="test",
    )
    assert settings.TEST_DATABASE_URL is None
