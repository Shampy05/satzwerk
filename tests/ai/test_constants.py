import pytest

from src.ai.constants import (
    TAXONOMY,
    WORD_CHOICE_CODE,
    CEFRLevel,
    Language,
    PatternCode,
    taxonomy_prompt_block,
)
from src.ai.prompts import get_critic_system_prompt, get_system_prompt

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


@pytest.mark.invariant(8)
def test_stage_is_set_only_on_movement_codes():
    stages = {
        code: meta["stage"]
        for code, meta in TAXONOMY.items()
        if meta["stage"] is not None
    }
    assert stages == MOVEMENT_STAGES


@pytest.mark.invariant(8)
def test_every_code_has_a_cefr_level():
    assert all(meta["cefr"] in CEFRLevel for meta in TAXONOMY.values())


@pytest.mark.invariant(6)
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


def test_every_code_has_a_learner_facing_name_and_summary():
    for code, meta in TAXONOMY.items():
        assert meta["display_name"].strip(), code
        assert meta["display_summary"].strip(), code


def test_the_learner_facing_text_stays_out_of_the_prompts():
    for language in Language:
        prompt = get_system_prompt(language)
        for meta in TAXONOMY.values():
            if meta["display_summary"] != meta["summary"]:
                assert meta["display_summary"] not in prompt


@pytest.mark.invariant(10)
@pytest.mark.parametrize("language", list(Language))
def test_word_choice_code_is_the_languages_untreatable_code(language: Language):
    meta = TAXONOMY[WORD_CHOICE_CODE[language]]
    assert meta["language"] == language
    assert not meta["treatable"]


@pytest.mark.parametrize("language", list(Language))
def test_analyzer_and_critic_both_handle_vocabulary_gaps(language: Language):
    code = WORD_CHOICE_CODE[language].value
    for prompt in (get_system_prompt(language), get_critic_system_prompt(language)):
        assert "Vocabulary Gap" in prompt
        assert f"`{code}`" in prompt
