import asyncio

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from valkey.exceptions import ValkeyError

from src.cache import valkey_client
from src.dependencies import DbDep

health_router = APIRouter(prefix="/health", tags=["health"])

# A hung dependency must fail the probe, not stall it.
_CHECK_TIMEOUT_SECONDS = 2.0


@health_router.get("/live", status_code=status.HTTP_200_OK)
async def liveness():
    return {"status": "alive"}


@health_router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness(db: DbDep):
    """Ready only when Postgres and Valkey both answer; the body says which failed."""
    try:
        async with asyncio.timeout(_CHECK_TIMEOUT_SECONDS):
            await db.execute(text("SELECT 1"))
        database = "ok"
    except (SQLAlchemyError, OSError, TimeoutError):
        database = "unavailable"

    try:
        async with asyncio.timeout(_CHECK_TIMEOUT_SECONDS):
            await valkey_client.ping()
        cache = "ok"
    except (ValkeyError, OSError, TimeoutError):
        cache = "unavailable"

    if database == cache == "ok":
        return {"status": "ready", "database": database, "cache": cache}
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"status": "unavailable", "database": database, "cache": cache},
    )
