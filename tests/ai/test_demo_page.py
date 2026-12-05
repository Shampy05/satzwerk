import json
import re

import pytest
from httpx import ASGITransport, AsyncClient

from scripts.build_demo_css import OUTPUT, is_current
from src.ai.constants import TAXONOMY, PatternCode
from src.ai.demo_assets import DEMO_CSP, STATIC_DIR, accepts_gzip
from src.ai.demo_html import DEMO_CSS, DEMO_HTML, taxonomy_json
from src.main import app


@pytest.fixture
async def demo_client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


def test_compiled_css_is_current():
    assert is_current(), (
        "src/ai/demo.css is stale: run `make css` and commit the result"
    )


def test_page_describes_every_pattern_from_the_taxonomy():
    assert "__TAXONOMY_JSON__" not in DEMO_HTML
    assert f"const TAXONOMY_DESCRIPTIONS = {taxonomy_json()};" in DEMO_HTML

    descriptions = json.loads(taxonomy_json())
    assert set(descriptions) == {code.value for code in PatternCode}
    for code, meta in TAXONOMY.items():
        assert descriptions[code.value] == {
            "name": meta["display_name"],
            "cefr": meta["cefr"].value,
            "summary": meta["display_summary"],
        }


def test_pattern_descriptions_cannot_close_the_script(monkeypatch: pytest.MonkeyPatch):
    meta = dict(TAXONOMY[PatternCode.ORTH], display_summary="</script><b>")
    monkeypatch.setitem(TAXONOMY, PatternCode.ORTH, meta)

    assert "</script>" not in taxonomy_json()


def test_page_inlines_the_compiled_css():
    assert "__DEMO_CSS__" not in DEMO_HTML
    assert DEMO_CSS.strip() in DEMO_HTML
    assert OUTPUT.read_text().strip() == DEMO_CSS.strip()


def test_page_loads_nothing_from_another_origin():
    assert not re.search(r"""(src|href)=["']?(https?:)?//""", DEMO_HTML)
    assert not re.search(r"url\((https?:)?//", DEMO_CSS)
    assert "cdn.tailwindcss.com" not in DEMO_HTML
    assert "fonts.googleapis.com" not in DEMO_HTML


def test_every_font_the_css_names_is_shipped():
    urls = re.findall(r"url\(/ai/static/([^)]+)\)", DEMO_CSS)
    assert urls
    for url in urls:
        assert (STATIC_DIR / url).is_file(), url


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("gzip", True),
        ("br, gzip, deflate", True),
        ("GZIP;q=0.5", True),
        ("*", True),
        ("gzip;q=0", False),
        ("br, deflate", False),
        ("identity", False),
        ("", False),
    ],
)
def test_accepts_gzip(header: str, expected: bool):
    assert accepts_gzip(header) is expected


async def test_demo_is_served_gzipped_with_a_csp(demo_client: AsyncClient):
    response = await demo_client.get("/ai/demo", headers={"Accept-Encoding": "gzip"})
    assert response.status_code == 200
    assert response.headers["content-encoding"] == "gzip"
    assert response.headers["content-type"] == "text/html; charset=utf-8"
    assert response.headers["content-security-policy"] == DEMO_CSP
    assert response.headers["referrer-policy"] == "no-referrer"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["vary"] == "Accept-Encoding"
    assert response.text == DEMO_HTML


async def test_demo_without_gzip_is_served_plain(demo_client: AsyncClient):
    response = await demo_client.get(
        "/ai/demo", headers={"Accept-Encoding": "identity"}
    )
    assert response.status_code == 200
    assert "content-encoding" not in response.headers
    assert response.headers["content-security-policy"] == DEMO_CSP
    assert response.text == DEMO_HTML


def test_csp_allows_no_third_party_origin():
    assert "http" not in DEMO_CSP
    assert "default-src 'none'" in DEMO_CSP
    assert "connect-src 'self'" in DEMO_CSP
    assert "frame-ancestors 'none'" in DEMO_CSP


async def test_fonts_are_served_with_immutable_caching(demo_client: AsyncClient):
    response = await demo_client.get("/ai/static/fonts/inter-v20-latin.woff2")
    assert response.status_code == 200
    assert response.headers["content-type"] == "font/woff2"
    assert response.headers["cache-control"] == "public, max-age=31536000, immutable"


async def test_static_mount_does_not_serve_source(demo_client: AsyncClient):
    for path in (
        "/ai/static/../demo_html.py",
        "/ai/static/%2e%2e/demo_html.py",
        "/ai/static/missing.woff2",
    ):
        response = await demo_client.get(path)
        assert response.status_code == 404
        assert "cache-control" not in response.headers


def test_draft_textarea_starts_empty_with_collapsed_example_trigger():
    match = re.search(
        r'<textarea[^>]*id="draftInput"[^>]*>(.*?)</textarea>',
        DEMO_HTML,
        flags=re.DOTALL,
    )
    assert match is not None
    assert match.group(1) == ""
    assert 'id="examplesToggleBtn"' in DEMO_HTML
    assert 'aria-controls="examplesTray"' in DEMO_HTML
    assert re.search(r'id="examplesTray"[^>]*class="[^"]*\bhidden\b', DEMO_HTML)


def test_revision_dims_cards_and_studio_guards_state_loss():
    assert "resultsSection.classList.add('is-checking')" in DEMO_HTML
    assert "STUDIO_KEY_PREFIX = 'satzwerk.studio.'" in DEMO_HTML
    assert 'id="confirmModal"' in DEMO_HTML
    assert 'role="alertdialog"' in DEMO_HTML
    assert 'onclick="confirmStartOver()"' in DEMO_HTML


def test_unanalysable_submission_shows_the_servers_message():
    """L28: a 422 on `text` says why the Draft was turned away. Other 422s are
    failed LLM loops and keep the generic "try again" copy."""
    assert "response.status === 422 && data && data.field === 'text'" in DEMO_HTML


def test_pedagogical_copy_and_terminology_follow_glossary():
    for banned in (
        "Great job",
        "Looks great",
        "Show Answer",
        "fix your own mistakes",
        "'issue' : 'issues'",
        "requirement-box",
    ):
        assert banned not in DEMO_HTML, banned

    assert "Show Correction &rarr;" in DEMO_HTML
    assert "Showing the Correction forfeits Repair credit on this Draft." in DEMO_HTML
    assert "Repair credit forfeited for this Error." in DEMO_HTML
    assert "Draft completed in Revision" in DEMO_HTML
    assert "weakness-badge" in DEMO_HTML
    assert "/ai/ledger?language=" in DEMO_HTML
    assert 'id="ledgerStabilizing"' in DEMO_HTML
    assert "requirement-check" in DEMO_HTML
    assert '<button\n      id="streakBadge"' in DEMO_HTML


def test_mobile_layout_consolidates_chrome_and_scopes_quote_lookup():
    assert "nth-child" not in DEMO_HTML
    for removed in (
        'id="taskToggleBtn"',
        'id="taskCompactPeek"',
        "Compact view",
    ):
        assert removed not in DEMO_HTML, removed
    for expected in (
        'id="levelMenuBtn"',
        'id="levelPopover"',
        'id="streakPopover"',
        'aria-controls="streakPopover"',
        'class="writing-sheet"',
        'id="taskDismissBtn"',
        'id="draftSpotlight"',
        'id="wordCounter"',
        'id="textTypeSelect"',
        'id="taskExamTag"',
        '<button id="wordBankToggle" type="button" class="word-bank-toggle" aria-expanded="false"',
        '<div id="taskWordBankList" class="word-bank hidden">',
        "setWordBankOpen(Boolean(task.wordBankOpen))",
        "satzwerk.textType",
        "text_type: textType",
        "aim for about",
        'class="examples-shelf hidden"',
        'class="example-card"',
        "renderExamplePreviews(validLang)",
        "findQuoteSpanInDraft(textarea.value, quote, sentenceIndex)",
        "Already edited in Sentence",
        "autoResizeDraftInput",
        "scrollResultIntoView",
        "card-header-tool",
        "rung3-head",
        "rung3-summary",
        ".writing-sheet .sheet-header",
        "#examplesWrap.hidden ~ #analyzeBtn",
        ".card .rung-reveal:not(.hidden)",
        ".writing-sheet .confirmed-banner:not(.hidden)",
        "#draftInput { resize: none;",
    ):
        assert expected in DEMO_HTML, expected


def test_dark_mode_toggle_and_tokens():
    for expected in (
        ':root[data-theme="dark"]',
        "color-scheme: dark;",
        "--on-fir-ink:",
        "--key-shadow:",
        'id="themeToggleBtn"',
        'id="authThemeToggleBtn"',
        'onclick="toggleTheme()"',
        "THEME_KEY = 'satzwerk.theme'",
        "document.documentElement.dataset.theme",
    ):
        assert expected in DEMO_HTML, expected


def test_writing_and_revision_ergonomics_controls():
    for expected in (
        'id="editorTools"',
        'id="diacriticShiftBtn"',
        'id="diacriticKeys"',
        'id="hypothesisBtn"',
        'onclick="toggleDiacriticShift()"',
        'onclick="wrapHypothesisSelection()"',
        "renderDiacriticKeys(",
        "syncCardEditedStates()",
        "Edited · check Revision",
        "formatCardCountSummary(",
        "resolved since First submission",
    ):
        assert expected in DEMO_HTML, expected


def test_retro_craft_favicon_margin_rule_and_password_toggles():
    for expected in (
        'rel="icon" type="image/svg+xml" href="data:image/svg+xml,',
        "--margin-rule:",
        ".sheet-editor::before",
        'class="password-toggle"',
        "togglePasswordVisibility('signinPassword', this)",
        "togglePasswordVisibility('registerPassword', this)",
        "resetPasswordVisibility()",
    ):
        assert expected in DEMO_HTML, expected


def test_pedagogical_clarity_ladder_empty_state_and_ledger_popover():
    for expected in (
        "const LADDER_STEPS =",
        "renderCardLadderHtml(idx, effectiveRung)",
        "updateCardLadder(cardIdx, rungNumber)",
        'aria-label="Feedback Ladder"',
        'id="emptyStateGuide"',
        "Generate a targeted Writing Task above, or write freely here.",
        "updateEmptyStateGuide()",
        'id="accountPicker"',
        'onkeydown="handleLedgerDrawerKeydown(event)"',
        'id="ledgerWindowMeta"',
        "Active Weaknesses",
        "ledger-pattern",
        "ledger-cefr",
    ):
        assert expected in DEMO_HTML, expected


def test_accessibility_focus_rings_reduced_motion_and_popover_dismissal():
    assert "outline: 2px solid var(--fir-ink)" not in DEMO_HTML
    for expected in (
        "select:focus-visible",
        "outline: 3px solid var(--focus-moss);",
        "@media (prefers-reduced-motion: reduce)",
        ".animate-spin, .animate-pulse { animation: none !important; }",
        'id="levelPicker" class="level-picker" onkeydown="handleLevelPopoverKeydown(event)"',
        'id="streakPicker" class="streak-picker hidden" onkeydown="handleStreakPopoverKeydown(event)"',
        'id="accountPicker" class="account-picker" onkeydown="handleLedgerDrawerKeydown(event)"',
    ):
        assert expected in DEMO_HTML, expected
