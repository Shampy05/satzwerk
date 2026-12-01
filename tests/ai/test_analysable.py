"""The Unanalysable submission gate (learning plan L28).

Every case is pinned: a false rejection turns away a real learner, so the
rough-but-real cases matter as much as the junk ones.
"""

import pytest

from src.ai.analysable import FUNCTION_WORDS, unanalysable_reason
from src.ai.constants import Language

DE, FR = Language.DE, Language.FR


@pytest.mark.invariant(12)
@pytest.mark.parametrize(
    ("text", "language"),
    [
        ("Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit.", DE),
        ("Ich Haus gehen gestern.", DE),
        ("Der Hund ist groß.", DE),
        pytest.param("Ich habe ein parrot and a dog.", DE, id="vocabulary-gaps"),
        ("Gestern ich habe gelesen. Morgen ich gehe zu den Park.", DE),
        ("Je m'appelle Marie. J'habite à Paris.", FR),
        ("Je suis allé ?au? cinéma hier soir.", FR),
        ("Hier je mange une pomme verte.", FR),
        ("Je veux un parrot pour mon anniversaire.", FR),
    ],
)
def test_real_attempts_are_analysable(text: str, language: Language):
    """Rough learner text is exactly what the product exists to catch."""
    assert unanalysable_reason(text, language) is None


@pytest.mark.parametrize(
    ("text", "language"),
    [
        ("", DE),
        ("Hallo!", DE),
        ("Ich gehe.", DE),
        ("?Bonjour?", FR),
        ("Merci beaucoup.", FR),
    ],
)
def test_fewer_than_three_words_is_too_short(text: str, language: Language):
    assert unanalysable_reason(text, language) == "too_short"


@pytest.mark.parametrize(
    ("text", "language"),
    [
        ("I am going to the station because I have no time.", DE),
        ("I am going to the station because I have no time.", FR),
        ("I'm sure it's fine, don't worry, we'd love it.", FR),
        ("asdf jkl qwer uiop zxcv", DE),
        ("Je vais à la gare parce que je n'ai pas le temps.", DE),
        ("Ich gehe zum Bahnhof, weil ich keine Zeit habe.", FR),
        pytest.param("Haus blau Tisch Fenster", DE, id="bare-nouns-accepted-loss"),
    ],
)
def test_text_mostly_not_in_the_drafts_language_is_rejected(
    text: str, language: Language
):
    assert unanalysable_reason(text, language) == "wrong_language"


_ENGLISH = {
    "a", "also", "am", "an", "as", "hat", "in", "man", "me", "on", "so",
    "son", "the", "to", "was", "war", "will", "d", "m", "s", "t",
}  # fmt: skip


@pytest.mark.parametrize("language", list(Language))
def test_function_words_exclude_english_lookalikes(language: Language):
    """Common English words, and the fragments of I'd, I'm, it's and don't,
    spelled like a function word would let English text pass by accident."""
    assert not FUNCTION_WORDS[language] & _ENGLISH


def test_function_word_lists_do_not_overlap():
    assert not FUNCTION_WORDS[DE] & FUNCTION_WORDS[FR]


@pytest.mark.parametrize("language", list(Language))
def test_every_language_has_function_words(language: Language):
    words = FUNCTION_WORDS[language]
    assert words
    assert all(w == w.lower() for w in words)
