"""Structured logging: structlog in front of stdlib ``logging``.

Every record (ours, uvicorn's, SQLAlchemy's, LiteLLM's) goes through one
``ProcessorFormatter`` and comes out as one line: JSON outside development,
coloured key=value locally. Each line carries the active OTel ``trace_id`` and
``span_id`` so a log line can be joined to its trace.

structlog events reach stdlib as ``msg=<event name>`` with the fields in
``extra`` (``render_to_log_kwargs``), so other handlers attached to the root
logger (the OTel log bridge, Sentry breadcrumbs) see a clean message and
structured attributes instead of a stringified dict. Field names must not
collide with ``LogRecord`` attributes (``name``, ``msg``, ``args``, ``module``,
``filename``, ``lineno``, ...).

Never log draft text, quotes, corrections, emails or tokens.
"""

import copy
import logging

import structlog
from opentelemetry import trace
from structlog.typing import EventDict, WrappedLogger

from src.config import settings

# Libraries that install their own handlers at import time (before this runs).
_THIRD_PARTY_LOGGERS = (
    "uvicorn",
    "uvicorn.error",
    "uvicorn.access",
    "LiteLLM",
    "LiteLLM Router",
    "LiteLLM Proxy",
)

# Record attributes libraries attach for their own bookkeeping: uvicorn's ANSI
# copy of the message, and LiteLLM's "already secret-redacted" stamp (a bare
# object(), which OTel cannot export and warns about on every record).
_INTERNAL_RECORD_ATTRS = ("color_message", "litellm_redacted")


def _drop_internal_attrs(
    _logger: WrappedLogger, _method: str, event_dict: EventDict
) -> EventDict:
    for key in _INTERNAL_RECORD_ATTRS:
        event_dict.pop(key, None)
    return event_dict


class StripInternalAttrs(logging.Filter):
    """Hand the handler a copy of the record without library bookkeeping
    attributes, leaving the original untouched for other handlers."""

    def filter(self, record: logging.LogRecord) -> logging.LogRecord:
        if not any(hasattr(record, key) for key in _INTERNAL_RECORD_ATTRS):
            return record
        stripped = copy.copy(record)
        for key in _INTERNAL_RECORD_ATTRS:
            stripped.__dict__.pop(key, None)
        return stripped


def _add_trace_context(
    _logger: WrappedLogger, _method: str, event_dict: EventDict
) -> EventDict:
    ctx = trace.get_current_span().get_span_context()
    if ctx.is_valid:
        event_dict["trace_id"] = format(ctx.trace_id, "032x")
        event_dict["span_id"] = format(ctx.span_id, "016x")
    return event_dict


def configure_logging() -> None:
    is_dev = settings.ENVIRONMENT == "development"

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.render_to_log_kwargs,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    renderer: structlog.typing.Processor = (
        structlog.dev.ConsoleRenderer()
        if is_dev
        else structlog.processors.JSONRenderer()
    )
    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=[
            structlog.stdlib.ExtraAdder(),
            _drop_internal_attrs,
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            _add_trace_context,
        ],
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            *([] if is_dev else [structlog.processors.dict_tracebacks]),
            renderer,
        ],
    )

    handler = logging.StreamHandler()
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(settings.LOG_LEVEL.upper())

    # Hand their records to the root handler so everything shares one format.
    for name in _THIRD_PARTY_LOGGERS:
        lib_logger = logging.getLogger(name)
        lib_logger.handlers = []
        lib_logger.propagate = True

    # warnings.warn(...) becomes a structured `py.warnings` log event.
    logging.captureWarnings(True)
