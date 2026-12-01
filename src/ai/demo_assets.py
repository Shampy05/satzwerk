"""How `GET /ai/demo` and its fonts are served (ADR 0007)."""

import gzip
from pathlib import Path

from fastapi import Response
from fastapi.responses import HTMLResponse
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from src.ai.demo_html import DEMO_HTML

STATIC_DIR = Path(__file__).with_name("static")

CSP_DIRECTIVES = (
    "default-src 'none'",
    "script-src 'unsafe-inline'",
    "style-src 'unsafe-inline'",
    "connect-src 'self'",
    "font-src 'self'",
    "img-src 'self' data:",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'none'",
)

DEMO_CSP = "; ".join(CSP_DIRECTIVES)

DEMO_HEADERS = {
    "Content-Security-Policy": DEMO_CSP,
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Vary": "Accept-Encoding",
}

_DEMO_HTML_GZIP = gzip.compress(DEMO_HTML.encode(), mtime=0)


def accepts_gzip(accept_encoding: str) -> bool:
    for part in accept_encoding.split(","):
        coding, _, params = part.strip().partition(";")
        if coding.strip().lower() not in ("gzip", "*"):
            continue
        quality = params.strip().removeprefix("q=").strip() if params else "1"
        try:
            return float(quality) > 0
        except ValueError:
            return False
    return False


def demo_response(accept_encoding: str) -> Response:
    if accepts_gzip(accept_encoding):
        return Response(
            content=_DEMO_HTML_GZIP,
            media_type="text/html; charset=utf-8",
            headers={**DEMO_HEADERS, "Content-Encoding": "gzip"},
        )
    return HTMLResponse(content=DEMO_HTML, headers=DEMO_HEADERS)


class ImmutableStaticFiles(StaticFiles):
    """Static files whose names change whenever their bytes do, so caches may keep them for a year."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            response.headers["X-Content-Type-Options"] = "nosniff"
        return response
