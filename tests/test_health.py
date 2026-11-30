import asyncio
from unittest.mock import AsyncMock

from valkey.exceptions import ConnectionError as ValkeyConnectionError

from src import cache


async def test_ready_when_database_and_cache_respond(client):
    response = await client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok", "cache": "ok"}


async def test_ready_fails_when_cache_is_down(client, monkeypatch):
    monkeypatch.setattr(
        cache.valkey_client,
        "ping",
        AsyncMock(side_effect=ValkeyConnectionError("down")),
    )
    response = await client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "ok",
        "cache": "unavailable",
    }


async def test_ready_fails_when_database_is_down(client, db_session, monkeypatch):
    from sqlalchemy.exc import OperationalError

    monkeypatch.setattr(
        db_session,
        "execute",
        AsyncMock(side_effect=OperationalError("SELECT 1", {}, Exception("down"))),
    )
    response = await client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "unavailable",
        "cache": "ok",
    }


async def test_ready_fails_fast_when_cache_hangs(client, monkeypatch):
    async def hang():
        await asyncio.sleep(10)

    monkeypatch.setattr("src.health._CHECK_TIMEOUT_SECONDS", 0.05)
    monkeypatch.setattr(cache.valkey_client, "ping", hang)

    response = await client.get("/health/ready")
    assert response.status_code == 503
    assert response.json()["cache"] == "unavailable"
