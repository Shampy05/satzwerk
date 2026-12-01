"""A prompt, model or word-count change must come with a deliberate ANALYZER_VERSION decision.

The cache key and every carryover row carry ANALYZER_VERSION. If the prompts
change and the version doesn't, cached Cards from the old prompts are served
and recorded under the version of the new ones. See `scripts/stamp_analyzer.py`.
"""

from scripts.stamp_analyzer import fingerprint, read_stamp
from src.ai.constants import ANALYZER_VERSION


def test_the_stamp_matches_the_analyzer_version():
    version, _ = read_stamp()
    assert version == ANALYZER_VERSION, (
        f"ANALYZER_VERSION is {ANALYZER_VERSION} but the stamp says {version}: "
        "run `make stamp` and commit src/ai/analyzer.stamp"
    )


def test_prompts_models_and_word_count_are_unchanged_since_the_stamp():
    _, digest = read_stamp()
    assert digest == fingerprint(), (
        f"Prompts, default models or count_words changed, but ANALYZER_VERSION is "
        f"still {ANALYZER_VERSION}. If the change can affect which Cards are "
        "produced, bump ANALYZER_VERSION, then run `make stamp`. If it can't, "
        "run `make stamp` alone. Commit src/ai/analyzer.stamp either way."
    )
