import logging

import langsmith.utils as ls_utils
import pytest
from fastapi import FastAPI
from opentelemetry.sdk.trace import TracerProvider

from src.ai import metrics as ai_metrics
from src.ai.metrics import LLMMetricsLogger
from src.config import settings
from src.logging_config import _add_trace_context
from src.observability import (
    _otlp_base_endpoint,
    _otlp_headers,
    _scrub_event,
    setup_observability,
)


class _RecordingHistogram:
    def __init__(self) -> None:
        self.calls: list[tuple[float, dict]] = []

    def record(self, value: float, attributes: dict) -> None:
        self.calls.append((value, attributes))


class _RecordingCounter:
    def __init__(self) -> None:
        self.calls: list[tuple[float, dict]] = []

    def add(self, value: float, attributes: dict) -> None:
        self.calls.append((value, attributes))


@pytest.fixture
def llm_cost(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr(ai_metrics, "llm_cost", counter)
    return counter


@pytest.fixture
def llm_histograms(monkeypatch):
    tokens, duration = _RecordingHistogram(), _RecordingHistogram()
    monkeypatch.setattr(ai_metrics, "llm_token_usage", tokens)
    monkeypatch.setattr(ai_metrics, "llm_operation_duration", duration)
    return tokens, duration


def test_llm_success_records_tokens_and_duration_per_deployment(llm_histograms):
    tokens, duration = llm_histograms
    LLMMetricsLogger().record(
        {
            "model": "gpt-4o-mini",
            "model_group": "critic",
            "custom_llm_provider": "openai",
            "prompt_tokens": 120,
            "completion_tokens": 30,
            "response_time": 1.5,
        },
        failed=False,
    )

    assert duration.calls == [
        (
            1.5,
            {
                "gen_ai.operation.name": "chat",
                "gen_ai.request.model": "gpt-4o-mini",
                "satzwerk.llm.deployment": "critic",
                "gen_ai.provider.name": "openai",
            },
        )
    ]
    assert [(v, a["gen_ai.token.type"]) for v, a in tokens.calls] == [
        (120, "input"),
        (30, "output"),
    ]


def test_llm_failure_records_duration_with_error_type_and_no_tokens(llm_histograms):
    tokens, duration = llm_histograms
    LLMMetricsLogger().record(
        {
            "model": "gpt-4o-mini",
            "model_group": "generator",
            "response_time": 0.2,
            "prompt_tokens": 0,
            "error_information": {"error_class": "RateLimitError"},
        },
        failed=True,
    )

    assert tokens.calls == []
    assert duration.calls[0][1]["error.type"] == "RateLimitError"


def test_llm_success_records_cost_per_deployment(llm_histograms, llm_cost):
    LLMMetricsLogger().record(
        {"model": "gpt-4o-mini", "model_group": "generator", "response_cost": 0.0042},
        failed=False,
    )

    assert [(v, a["satzwerk.llm.deployment"]) for v, a in llm_cost.calls] == [
        (0.0042, "generator")
    ]


def test_llm_cost_skipped_when_unpriced_or_failed(llm_histograms, llm_cost):
    logger = LLMMetricsLogger()
    logger.record({"model_group": "critic", "response_cost": None}, failed=False)
    logger.record({"model_group": "critic", "response_cost": 0.5}, failed=True)

    assert llm_cost.calls == []


def test_llm_record_ignores_missing_payload(llm_histograms):
    LLMMetricsLogger().record(None, failed=False)
    assert llm_histograms[0].calls == llm_histograms[1].calls == []


def test_scrub_event_drops_bodies_cookies_and_user():
    event = {
        "request": {
            "url": "/ai/analyze-draft",
            "data": {"draft": "Ich gehe"},
            "cookies": "x",
        },
        "user": {"email": "learner@example.com"},
        "message": "boom",
    }

    scrubbed = _scrub_event(event, {})

    assert scrubbed == {"request": {"url": "/ai/analyze-draft"}, "message": "boom"}


@pytest.mark.parametrize(
    ("base", "traces", "expected"),
    [
        ("http://lgtm:4318/", None, "http://lgtm:4318"),
        (None, "http://localhost:4318/v1/traces", "http://localhost:4318"),
        (None, None, None),
    ],
)
def test_otlp_base_endpoint(monkeypatch, base, traces, expected):
    monkeypatch.setattr("src.observability.settings.OTEL_EXPORTER_OTLP_ENDPOINT", base)
    monkeypatch.setattr(
        "src.observability.settings.OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", traces
    )
    assert _otlp_base_endpoint() == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        # Grafana Cloud's copy-paste form: the space after "Basic" is URL-encoded.
        (
            "Authorization=Basic%20dXNlcjp0b2tlbg==",
            {"authorization": "Basic dXNlcjp0b2tlbg=="},
        ),
        ("a=1, b=2", {"a": "1", "b": "2"}),
        (None, None),
        ("", None),
    ],
)
def test_otlp_headers(monkeypatch, raw, expected):
    monkeypatch.setattr("src.observability.settings.OTEL_EXPORTER_OTLP_HEADERS", raw)
    assert _otlp_headers() == expected


def test_log_events_carry_active_trace_ids():
    tracer = TracerProvider().get_tracer("test")
    with tracer.start_as_current_span("request") as span:
        ctx = span.get_span_context()
        event = _add_trace_context(logging.getLogger(), "info", {"event": "x"})

    assert event["trace_id"] == format(ctx.trace_id, "032x")
    assert event["span_id"] == format(ctx.span_id, "016x")


def test_log_events_outside_a_span_have_no_trace_ids():
    assert _add_trace_context(logging.getLogger(), "info", {"event": "x"}) == {
        "event": "x"
    }


# --- LangSmith in production (D30) ---

_TRACING_VARS = (
    "LANGSMITH_TRACING",
    "LANGSMITH_TRACING_V2",
    "LANGCHAIN_TRACING",
    "LANGCHAIN_TRACING_V2",
)


@pytest.fixture
def tracing_requested(monkeypatch):
    """Every variable LangSmith reads says "on", as if .env were copied into prod."""
    for var in _TRACING_VARS:
        monkeypatch.setenv(var, "true")
    monkeypatch.setattr(settings, "LANGCHAIN_TRACING_V2", "true")
    ls_utils.get_env_var.cache_clear()
    yield
    ls_utils.get_env_var.cache_clear()


def _langsmith_tracing_after_setup() -> bool:
    setup_observability(FastAPI())
    ls_utils.get_env_var.cache_clear()
    return ls_utils.tracing_is_enabled() is True


def test_langsmith_tracing_forced_off_in_production(tracing_requested, monkeypatch):
    # Traces carry learners' full Drafts.
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    assert _langsmith_tracing_after_setup() is False


def test_langsmith_tracing_in_production_needs_explicit_opt_in(
    tracing_requested, monkeypatch
):
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(settings, "LANGSMITH_ALLOW_IN_PRODUCTION", True)
    assert _langsmith_tracing_after_setup() is True


def test_langsmith_tracing_untouched_in_development(tracing_requested, monkeypatch):
    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    assert _langsmith_tracing_after_setup() is True
