---
status: accepted
---

# Compiled, committed CSS for the demo page

The demo page (`GET /ai/demo`) used to load the Tailwind Play CDN. That script was unpinned and had no Subresource Integrity check. It compiled CSS in the browser on every load, blocked rendering, and ran with full access to `localStorage`, where the access and refresh tokens live (ADR 0004). Fonts came from Google Fonts, which sent every learner's IP address to Google.

## Decisions

- **Tailwind is compiled ahead of time and the output is committed.** `make css` runs `scripts/build_demo_css.py`. The script downloads the Tailwind standalone CLI (no Node), checks it against the SHA-256 published with the release, and writes `src/ai/demo.css` from `web/tailwind.config.js` and `web/demo.input.css`, scanning `src/ai/demo_html.py`. It also writes `src/ai/demo.css.sha256`, a hash of every input. `tests/ai/test_demo_page.py` recomputes that hash and fails when the CSS is stale, so neither pytest nor CI needs the CLI. A build stage in the Dockerfile was rejected: `make dev` and the tests would never see the real CSS, and every image build would download a binary.
- **The CSS is inlined.** `demo_html.py` reads `demo.css` at import and puts it in a `<style>` after the page's own `<style>`, which is where the Play CDN injected its sheet, so the cascade is unchanged. The page stays one response with no extra render-blocking request. A hashed `/ai/demo.css` route would only pay off once repeat visits and page size justified caching it separately.
- **Tailwind is pinned at 3.4.17**, the version the Play CDN was serving, because visual parity was the acceptance bar. v4 changes what `shadow-sm`, `outline-none`, placeholder colour and button cursors render. The three `shadow-xs`/`shadow-2xs` classes were v4 names that v3 never generated, so they were deleted. Moving to v4, or dropping Tailwind for the DESIGN.md tokens, is a separate decision for the polish pass.
- **Fonts are self-hosted.** Inter and JetBrains Mono ship as variable woff2 files, Latin and Latin Extended subsets only (é, ü, ß, œ), under `src/ai/static/fonts/` with their OFL licences. They are served by an `/ai/static` mount that sets `Cache-Control: public, max-age=31536000, immutable`, so a file's name must change whenever its bytes do (the upstream version is in the name). The Latin Inter face is preloaded.
- **The page sends a Content-Security-Policy:** `default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; font-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`, plus `X-Content-Type-Options: nosniff`. Because of `'unsafe-inline'` it does **not** stop an injected inline script. What it does is block every third-party script, stop `fetch` from sending tokens to another origin, and prevent framing. Output escaping (ADR 0004) remains the XSS defence.
- **The page is gzipped once, at import.** The route serves the precompressed bytes when the request accepts gzip (86 KB becomes 20 KB). The page contains no secrets or reflected input, so compressing it carries no BREACH risk. That is why this is not app-wide `GZipMiddleware`.

## Consequences

- Any edit to `demo_html.py`, the Tailwind config or the input CSS needs `make css` and a commit of both outputs, or pytest fails.
- On a phone throttled to slow 4G with a 4× CPU slowdown, first paint went from 1580 ms to 356 ms, the bytes from 249 KB to 70 KB and the requests from 4 to 2. Screenshots at 390 px and 1280 px matched pixel for pixel, and axe results, tap targets and tab order were unchanged.
- **Follow-up, strict CSP:** dropping `'unsafe-inline'` from `script-src` means moving the page's inline `onclick=`/`onsubmit=` handlers to delegated listeners and allowing the remaining inline script by hash. It belongs with the httpOnly refresh-cookie item in the deployment plan.
