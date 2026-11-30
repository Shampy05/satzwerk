from src.ai.constants import (
    TAXONOMY,
    CEFRLevel,
    Language,
    PatternCode,
    taxonomy_prompt_block,
)
from src.ai.demo_html import DEMO_HTML

# AGENTS.md invariant 8: `stage` is set only on constituent-movement codes.
MOVEMENT_STAGES = {
    PatternCode.WO_SEP: 3,
    PatternCode.WO_KLAM: 3,
    PatternCode.WO_V2: 4,
    PatternCode.WO_VF: 5,
    PatternCode.PRO_REL: 5,
    PatternCode.FR_NEG: 3,
    PatternCode.FR_CLIT: 4,
    PatternCode.FR_REL: 5,
}


def test_every_pattern_code_has_taxonomy_metadata():
    assert set(TAXONOMY) == set(PatternCode)


def test_stage_is_set_only_on_movement_codes():
    stages = {
        code: meta["stage"]
        for code, meta in TAXONOMY.items()
        if meta["stage"] is not None
    }
    assert stages == MOVEMENT_STAGES


def test_codes_are_language_prefixed():
    for code, meta in TAXONOMY.items():
        assert code.value.startswith("FR-") == (meta["language"] == Language.FR), code


def test_french_plural_and_cest_codes():
    plural = TAXONOMY[PatternCode.FR_PL]
    assert plural["language"] == Language.FR
    assert plural["cefr"] == CEFRLevel.A1
    assert plural["treatable"] is True

    cest = TAXONOMY[PatternCode.FR_CEST]
    assert cest["language"] == Language.FR
    assert cest["cefr"] == CEFRLevel.A2
    assert cest["treatable"] is True

    block = taxonomy_prompt_block(Language.FR)
    assert "FR-PL" in block
    assert "FR-CEST" in block
    assert "FR-PL" not in taxonomy_prompt_block(Language.DE)


def test_demo_ui_describes_every_pattern_code():
    for code in PatternCode:
        assert f'"{code.value}":' in DEMO_HTML, code
