# ---------------
# Stage 1: Builder
# ---------------

FROM python:3.12-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

COPY . /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# ---------------
# Stage 2: Final Runtime
# ---------------

FROM python:3.12-slim-bookworm AS runner

# uvicorn already parses X-Forwarded-* headers, but only trusts them from
# 127.0.0.1. On Cloud Run every request arrives from Google's front end, so
# trust any peer: the container is only reachable through that front end.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    FORWARDED_ALLOW_IPS="*"

# Price LLM calls from the model map bundled with the pinned LiteLLM instead of
# downloading one at every boot, so the cost metric (and the spend alert) can't
# change or go blind with an upstream edit or a failed fetch.
ENV LITELLM_LOCAL_MODEL_COST_MAP=True

RUN groupadd --system --gid 1001 appgroup && \
    useradd --system --uid 1001 --gid 1001 --no-create-home appuser

WORKDIR /app

COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv
COPY --from=builder --chown=appuser:appgroup /app/src /app/src
COPY --from=builder --chown=appuser:appgroup /app/pyproject.toml /app/pyproject.toml
# The satzwerk-migrate job runs `alembic upgrade head` from this same image.
COPY --from=builder --chown=appuser:appgroup /app/alembic.ini /app/alembic.ini
COPY --from=builder --chown=appuser:appgroup /app/migrations /app/migrations

USER appuser

# The image has no .git, so Sentry can't infer the release. Build with
#   docker build --build-arg SENTRY_RELEASE=$(git rev-parse HEAD) .
# Declared late so changing it doesn't invalidate the layers above.
ARG SENTRY_RELEASE=""
ENV SENTRY_RELEASE=${SENTRY_RELEASE}

EXPOSE 8000

# start fastapi server
CMD [ "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000" ]
