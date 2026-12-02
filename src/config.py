from typing import Literal

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )
    DATABASE_URL: PostgresDsn
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 0
    TEST_DATABASE_URL: str | None = None
    VALKEY_URL: str = "valkey://localhost:6379"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    BCRYPT_ROUNDS: int = Field(default=12, ge=4, le=31)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    OTP_EXPIRATION_SECONDS: int = 900
    OTP_COOLDOWN_SECONDS: int = 60
    ENVIRONMENT: str = "development"
    PUBLIC_BASE_URL: str = "http://localhost:8000"

    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 1026
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_SECURITY: Literal["none", "starttls", "tls"] = "none"
    EMAILS_FROM_EMAIL: str = "noreply@satzwerk.local"

    OPENAI_LLM_MODEL: str = "openai/gpt-6.1-terra"
    CRITIC_LLM_MODEL: str = "openai/gpt-6.1-terra"
    LLM_REASONING_EFFORT: Literal["none", "low", "medium", "high"] = "low"
    AI_MAX_ITERATIONS: int = 3
    DRAFT_RETENTION_DAYS: int = 30

    LANGCHAIN_TRACING_V2: str = "false"
    LANGCHAIN_API_KEY: str | None = None
    LANGCHAIN_PROJECT: str = "satzwerk"
    LANGSMITH_ALLOW_IN_PRODUCTION: bool = False
    OTEL_SERVICE_NAME: str = "satzwerk-api"
    OTEL_EXPORTER_OTLP_TRACES_ENDPOINT: str | None = None
    OTEL_EXPORTER_OTLP_ENDPOINT: str | None = None
    OTEL_EXPORTER_OTLP_HEADERS: str | None = None

    LOG_LEVEL: str = "INFO"

    SENTRY_DSN: str | None = None
    SENTRY_TRACES_SAMPLE_RATE: float | None = None


settings = Settings()  # pyright: ignore[reportCallIssue]
