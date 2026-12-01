from typing import Literal

from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )
    DATABASE_URL: PostgresDsn
    # Per-instance pool. Two apps share one db-f1-micro (~25 connections) and
    # each runs at most 2 instances, so keep pool + overflow at 5 (D13).
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 0
    # Only the test suite reads this; production has no test database.
    TEST_DATABASE_URL: str | None = None
    VALKEY_URL: str = "valkey://localhost:6379"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    OTP_EXPIRATION_SECONDS: int = 900
    OTP_COOLDOWN_SECONDS: int = 60
    ENVIRONMENT: str = "development"
    # Where learners reach the API; links in emails start here.
    PUBLIC_BASE_URL: str = "http://localhost:8000"

    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 1026
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    # "tls": implicit TLS (usually port 465). "starttls": upgrade a plain
    # connection (usually 587). "none": plain SMTP, for local Mailpit only.
    SMTP_SECURITY: Literal["none", "starttls", "tls"] = "none"
    EMAILS_FROM_EMAIL: str = "noreply@satzwerk.local"

    OPENAI_LLM_MODEL: str = "openai/gpt-6-luna"
    CRITIC_LLM_MODEL: str = "openai/gpt-6-luna"
    # Both deployments. Reasoning models accept only temperature 1 unless the
    # effort is "none" (LiteLLM silently drops any other value), so there is no
    # temperature setting. Non-reasoning models ignore this.
    LLM_REASONING_EFFORT: Literal["none", "low", "medium", "high"] = "low"
    AI_MAX_ITERATIONS: int = 3
    # Drafts (with their stored Cards) are deleted this long after their last
    # Submission. The privacy page states this period (ADR 0001).
    DRAFT_RETENTION_DAYS: int = 30

    LANGCHAIN_TRACING_V2: str = "false"
    LANGCHAIN_API_KEY: str | None = None
    LANGCHAIN_PROJECT: str = "satzwerk"
    # LangSmith traces hold learners' full Drafts, so production forces
    # tracing off unless this is set as well (D30).
    LANGSMITH_ALLOW_IN_PRODUCTION: bool = False
    OTEL_SERVICE_NAME: str = "satzwerk-api"
    OTEL_EXPORTER_OTLP_TRACES_ENDPOINT: str | None = None
    OTEL_EXPORTER_OTLP_ENDPOINT: str | None = None
    # W3C-style "key=value,key2=value2" (values URL-encoded), e.g. Grafana Cloud's
    # "Authorization=Basic%20<base64 instance:token>". Read here so it also
    # works from .env, which the OTel SDK itself never sees.
    OTEL_EXPORTER_OTLP_HEADERS: str | None = None

    LOG_LEVEL: str = "INFO"

    SENTRY_DSN: str | None = None
    # None disables Sentry tracing entirely (OTel owns tracing); 0.0 would still
    # continue incoming traces. Set a rate only to send spans to Sentry as well.
    SENTRY_TRACES_SAMPLE_RATE: float | None = None


settings = Settings()  # pyright: ignore[reportCallIssue]
