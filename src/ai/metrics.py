"""Domain metrics for the analysis pipeline.

Instruments come from the global (proxy) meter, so they are safe to create at
import time: they record nothing until ``setup_observability`` installs a
``MeterProvider``, and are no-ops when no OTLP endpoint is configured.

Attribute rule: only low-cardinality, non-personal values. Never a user id,
draft text, quote or correction.
"""

from typing import Any, Literal

from litellm.integrations.custom_logger import CustomLogger
from opentelemetry import metrics

meter = metrics.get_meter("satzwerk")

DeterministicCheck = Literal[
    "verbatim",
    "leak",
    "noop",
    "empty",
    "language",
    "order",
    "determiner",
    "hypothesis",
    "coverage",
    "gap",
]
SemanticCheck = Literal[
    "semantic.code",
    "semantic.false_positive",
    "semantic.missed_error",
    "semantic.gap",
    "semantic.explanation",
    "semantic.correction",
]
RejectionCheck = DeterministicCheck | SemanticCheck
CacheResult = Literal["hit", "miss", "error"]
WritingTaskCheck = Literal["requirements", "word_bank", "empty", "leak", "jargon"]

analysis_iterations = meter.create_histogram(
    "satzwerk.analysis.iterations",
    unit="{iteration}",
    description="Generator passes needed per uncached analysis.",
    explicit_bucket_boundaries_advisory=[1, 2, 3, 4, 5],
)

evaluator_rejections = meter.create_counter(
    "satzwerk.evaluator.rejections",
    unit="{rejection}",
    description=(
        "Generator outputs rejected by an evaluator, by check. Each failing "
        "card counts once per check; semantic.* checks are the critic's rules."
    ),
)

analysis_failures = meter.create_counter(
    "satzwerk.analysis.failures",
    unit="{analysis}",
    description=(
        "Analyses that exhausted AI_MAX_ITERATIONS without one result passing "
        "every exact check (HTTP 422)."
    ),
)

analysis_degraded = meter.create_counter(
    "satzwerk.analysis.degraded",
    unit="{analysis}",
    description=(
        "Degraded analyses: AI_MAX_ITERATIONS exhausted while the critic still "
        "objected, so the last result that passed every exact check was served."
    ),
)

writing_task_rejections = meter.create_counter(
    "satzwerk.writing_task.rejections",
    unit="{rejection}",
    description="Generated Writing Tasks rejected by a deterministic check, by check.",
)

submission_rejections = meter.create_counter(
    "satzwerk.submission.rejections",
    unit="{submission}",
    description=(
        "Unanalysable submissions turned away before any LLM call, by check "
        "(too_short, wrong_language)."
    ),
)

cache_lookups = meter.create_counter(
    "satzwerk.cache.lookups",
    unit="{lookup}",
    description="Draft-analysis cache reads by result.",
)

llm_token_usage = meter.create_histogram(
    "gen_ai.client.token.usage",
    unit="{token}",
    description="Tokens used per LLM call.",
    explicit_bucket_boundaries_advisory=[
        1,
        4,
        16,
        64,
        256,
        1024,
        4096,
        16384,
        65536,
        262144,
        1048576,
    ],
)

llm_operation_duration = meter.create_histogram(
    "gen_ai.client.operation.duration",
    unit="s",
    description="Wall time per LLM call.",
    explicit_bucket_boundaries_advisory=[
        0.01,
        0.02,
        0.04,
        0.08,
        0.16,
        0.32,
        0.64,
        1.28,
        2.56,
        5.12,
        10.24,
        20.48,
        40.96,
        81.92,
    ],
)

llm_cost = meter.create_counter(
    "satzwerk.llm.cost",
    unit="{USD}",
    description=(
        "LLM spend in US dollars, as priced by LiteLLM. Calls whose model has no "
        "known price (response_cost is None) are not counted."
    ),
)


class LLMMetricsLogger(CustomLogger):
    """LiteLLM callback that records gen_ai.client.* metrics per Router call.

    ``satzwerk.llm.deployment`` is the Router model group (``generator`` or
    ``critic``), so the two roles can be compared on cost and latency.
    """

    @staticmethod
    def _attributes(payload: dict[str, Any]) -> dict[str, str]:
        attributes = {
            "gen_ai.operation.name": "chat",
            "gen_ai.request.model": str(payload.get("model") or "unknown"),
            "satzwerk.llm.deployment": str(payload.get("model_group") or "unknown"),
        }
        if provider := payload.get("custom_llm_provider"):
            attributes["gen_ai.provider.name"] = str(provider)
        return attributes

    def record(self, payload: dict[str, Any] | None, *, failed: bool) -> None:
        if not payload:
            return
        attributes = self._attributes(payload)
        if failed:
            attributes["error.type"] = str(
                (payload.get("error_information") or {}).get("error_class") or "unknown"
            )

        if (response_time := payload.get("response_time")) is not None:
            llm_operation_duration.record(float(response_time), attributes)

        if failed:
            return
        if cost := payload.get("response_cost"):
            llm_cost.add(float(cost), attributes)
        for token_type, key in (
            ("input", "prompt_tokens"),
            ("output", "completion_tokens"),
        ):
            if count := payload.get(key):
                llm_token_usage.record(
                    int(count), {**attributes, "gen_ai.token.type": token_type}
                )

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        self.record(kwargs.get("standard_logging_object"), failed=False)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        self.record(kwargs.get("standard_logging_object"), failed=True)
