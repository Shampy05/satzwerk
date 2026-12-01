from contextlib import asynccontextmanager

from fastapi import FastAPI

import src.auth.models  # noqa: F401
from src.ai.demo_assets import STATIC_DIR, ImmutableStaticFiles
from src.ai.router import ai_router
from src.auth.router import auth_router
from src.database import engine
from src.exceptions import AppException, app_exception_handler
from src.health import health_router
from src.logging_config import configure_logging
from src.observability import setup_observability


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


configure_logging()

app = FastAPI(lifespan=lifespan)
setup_observability(app)

app.include_router(auth_router)
app.include_router(ai_router)
app.include_router(health_router)
app.mount("/ai/static", ImmutableStaticFiles(directory=STATIC_DIR), name="ai-static")

app.add_exception_handler(AppException, app_exception_handler)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
