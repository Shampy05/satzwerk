import logging
import os
from typing import Any

import langsmith.utils as ls_utils
import sentry_sdk
from fastapi import FastAPI
from opentelemetry import metrics, trace
from opentelemetry._logs import set_logger_provider
from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.util.re import parse_env_headers

from src.config import settings
from src.database import engine
from src.logging_config import StripInternalAttrs

tracer = trace.get_tracer("satzwerk")

# Health probes are hit constantly and say nothing about user-facing latency.
_EXCLUDED_URLS = "/health"


def _otlp_base_endpoint() -> str | None:
    """Base OTLP/HTTP endpoint. Falls back to stripping ``/v1/traces`` off the
    traces-only variable, so existing ``.env`` files keep working."""
    if settings.OTEL_EXPORTER_OTLP_ENDPOINT:
        return settings.OTEL_EXPORTER_OTLP_ENDPOINT.rstrip("/")
    traces = settings.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT
    if traces:
        return traces.rstrip("/").removesuffix("/v1/traces")
    return None


def _otlp_headers() -> dict[str, str] | None:
    if not settings.OTEL_EXPORTER_OTLP_HEADERS:
        return None
    return dict(parse_env_headers(settings.OTEL_EXPORTER_OTLP_HEADERS, liberal=True))


def _scrub_event(event: Any, _hint: Any) -> Any:
    """Last line of defence: learner drafts and identities never leave the box."""
    request = event.get("request")
    if isinstance(request, dict):
        request.pop("data", None)
        request.pop("cookies", None)
    event.pop("user", None)
    return event


def _setup_sentry() -> None:
    if not settings.SENTRY_DSN:
        return
    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,
        # Release comes from SENTRY_RELEASE (set it at image build time).
        traces_sample_rate=settings.SENTRY_TRACES_SAMPLE_RATE,
        data_collection={
            "user_info": False,
            "http_bodies": [],
            "gen_ai": {"inputs": False, "outputs": False},
            # Frame locals would include `draft` (the learner's writing).
            "stack_frame_variables": False,
        },
        before_send=_scrub_event,
    )


# Every variable LangSmith reads to decide whether to trace.
_LANGSMITH_TRACING_VARS = (
    "LANGSMITH_TRACING",
    "LANGSMITH_TRACING_V2",
    "LANGCHAIN_TRACING",
    "LANGCHAIN_TRACING_V2",
)


def _setup_langsmith() -> None:
    if (
        settings.ENVIRONMENT == "production"
        and not settings.LANGSMITH_ALLOW_IN_PRODUCTION
    ):
        # Traces hold learners' full Drafts (D30). Override the process env
        # too: LangSmith reads it directly, e.g. from a copied .env.
        for var in _LANGSMITH_TRACING_VARS:
            os.environ[var] = "false"
    elif settings.LANGCHAIN_TRACING_V2.lower() == "true" and settings.LANGCHAIN_API_KEY:
        # Make .env's LangSmith settings visible to LangChain.
        os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
        os.environ.setdefault("LANGCHAIN_API_KEY", settings.LANGCHAIN_API_KEY)
        os.environ.setdefault("LANGCHAIN_PROJECT", settings.LANGCHAIN_PROJECT)
    # LangSmith caches env lookups; a value read before this point would stick.
    # Called directly so a langsmith change breaks loudly; its stubs hide lru_cache.
    ls_utils.get_env_var.cache_clear()  # pyright: ignore[reportFunctionMemberAccess]


def setup_observability(app: FastAPI) -> None:
    _setup_langsmith()
    _setup_sentry()

    base = _otlp_base_endpoint()
    if not base:
        return

    # Emit stable HTTP semconv (http.server.request.duration in seconds, with
    # http.route / http.response.status_code) instead of the legacy names.
    # Read once, when the first instrumentor initialises.
    os.environ.setdefault("OTEL_SEMCONV_STABILITY_OPT_IN", "http")
    traces_endpoint = settings.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT or f"{base}/v1/traces"
    if not traces_endpoint.endswith("/v1/traces"):
        traces_endpoint = f"{traces_endpoint.rstrip('/')}/v1/traces"

    attributes = {
        "service.name": settings.OTEL_SERVICE_NAME,
        "deployment.environment.name": settings.ENVIRONMENT,
    }
    # Same value Sentry uses as its release (baked in at image build time).
    if release := os.environ.get("SENTRY_RELEASE"):
        attributes["service.version"] = release
    resource = Resource.create(attributes)

    headers = _otlp_headers()

    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=traces_endpoint, headers=headers))
    )
    trace.set_tracer_provider(tracer_provider)

    meter_provider = MeterProvider(
        resource=resource,
        metric_readers=[
            PeriodicExportingMetricReader(
                OTLPMetricExporter(endpoint=f"{base}/v1/metrics", headers=headers)
            )
        ],
    )
    metrics.set_meter_provider(meter_provider)

    logger_provider = LoggerProvider(resource=resource)
    logger_provider.add_log_record_processor(
        BatchLogRecordProcessor(
            OTLPLogExporter(endpoint=f"{base}/v1/logs", headers=headers)
        )
    )
    set_logger_provider(logger_provider)
    otel_log_handler = LoggingHandler(
        level=logging.INFO, logger_provider=logger_provider
    )
    otel_log_handler.addFilter(StripInternalAttrs())
    logging.getLogger().addHandler(otel_log_handler)

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=tracer_provider,
        meter_provider=meter_provider,
        excluded_urls=_EXCLUDED_URLS,
    )
    HTTPXClientInstrumentor().instrument(
        tracer_provider=tracer_provider, meter_provider=meter_provider
    )
    SQLAlchemyInstrumentor().instrument(
        engine=engine.sync_engine,
        tracer_provider=tracer_provider,
        meter_provider=meter_provider,
        # 0.66b0 declares sqlalchemy < 2.1 and silently no-ops on 2.1.x. It only
        # hooks core engine/pool events, which 2.1 keeps; drop this once a
        # release widens the range.
        skip_dep_check=True,
    )
