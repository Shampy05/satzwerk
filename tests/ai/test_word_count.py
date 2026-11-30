"""The word count behind Errors per 100 words (learning plan L4, L5).

Changing this definition shifts every carryover rate, so each case is pinned.
"""

import pytest

from src.ai.utils import count_words


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ich gehe heute ins Kino.", 5),
        ("", 0),
        ("   \n\t ", 0),
        # French spaced punctuation is not a word.
        ("Tu viens ? Je pars !", 4),
        ("Il a dit : « Bonjour » ; puis il est parti.", 8),
        # An elided or hyphenated form is one word.
        ("L'homme est peut-être là.", 4),
        ("J'ai vu qu'il était parti.", 5),
        # Hypothesis markers wrap words; they add none and remove none.
        ("Ich gehe ?zu den? Bahnhof.", 5),
        ("Je parle ?au? professeur.", 4),
        # Dashes and ellipses standing alone are punctuation.
        ("Alors – bon … on y va.", 5),
        ("Ich habe 3 Katzen.", 4),
        ("Zeile eins\nZeile zwei", 4),
    ],
)
def test_count_words(text: str, expected: int):
    assert count_words(text) == expected
