"""Sentence splitting, hypothesis markers, the leak check and the word count.

The word count is behind Errors per 100 words (learning plan L4, L5). Changing it
shifts every carryover rate, so each case is pinned.
"""

import pytest

from src.ai.constants import PatternCode
from src.ai.schema import Card
from src.ai.utils import (
    count_words,
    hypothesis_markers,
    leaked_words,
    locate_sentence,
    split_sentences,
)


@pytest.mark.invariant(9)
def test_split_sentences_ignores_inline_hypothesis_markers():
    draft = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit. Morgen bleibe ich zu Hause!"
    sentences = split_sentences(draft)
    assert len(sentences) == 2
    assert sentences[0] == "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit."
    assert sentences[1] == "Morgen bleibe ich zu Hause!"


@pytest.mark.invariant(5, 9)
def test_locate_sentence_with_inline_markers_and_multiple_sentences():
    draft = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit. Gestern ich habe gearbeitet."
    assert locate_sentence(draft, "?zu den? Bahnhof") == 0
    assert locate_sentence(draft, "weil ich habe keine Zeit") == 0
    assert locate_sentence(draft, "Gestern ich habe") == 1


@pytest.mark.parametrize("space", [" ", " ", " "])
def test_split_sentences_handles_french_spaced_question_marks(space):
    draft = f"Tu viens{space}? Je pense ?que? oui. Pourquoi{space}? Je ne sais pas."
    assert split_sentences(draft) == [
        f"Tu viens{space}?",
        "Je pense ?que? oui.",
        f"Pourquoi{space}?",
        "Je ne sais pas.",
    ]


def test_split_sentences_spaced_question_mark_before_marker_in_next_sentence():
    draft = "Tu viens ? ?Où? vas-tu demain."
    assert split_sentences(draft) == ["Tu viens ?", "?Où? vas-tu demain."]


@pytest.mark.invariant(5)
def test_locate_sentence_with_french_spaced_question_marks():
    draft = "Tu viens ? Je pense ?que? oui. Il est parti."
    assert locate_sentence(draft, "?que? oui") == 1
    assert locate_sentence(draft, "Il est parti") == 2


def test_hypothesis_markers_returns_the_marked_phrases():
    assert hypothesis_markers(
        "Je parle ?au professeur? et ?à le? chef. Tu viens ?"
    ) == [
        "au professeur",
        "à le",
    ]


@pytest.mark.invariant(2)
def test_a_leak_of_one_added_word_is_caught():
    card = Card(
        quote="weil ich bin müde",
        pattern_code=PatternCode.WO_VF,
        explanation="After weil, 'bin' goes last: weil ich müde bin.",
        correction="weil ich müde bin",
    )
    assert leaked_words(card.quote, card.correction, card.explanation) == [
        "weil ich müde bin"
    ]


@pytest.mark.invariant(2)
@pytest.mark.parametrize(
    ("explanation", "leaked"),
    [
        ("In a clause with weil, the finite verb moves to the end.", []),
        ("Write it as: Weil ich müde bin.", ["weil ich müde bin"]),
    ],
)
def test_a_reorder_checks_the_whole_correction(explanation: str, leaked: list[str]):
    assert leaked_words("weil ich bin müde", "weil ich müde bin", explanation) == leaked


@pytest.mark.parametrize(
    ("explanation", "leaked"),
    [
        ("Country names like deutschland start with a capital.", []),
        ("Write Deutschland.", ["Deutschland"]),
    ],
)
def test_a_change_of_case_checks_the_correction_case_sensitively(
    explanation: str, leaked: list[str]
):
    assert leaked_words("deutschland", "Deutschland", explanation) == leaked


def test_an_added_word_is_matched_as_a_whole_word():
    assert leaked_words("zu dem", "zum", "Some prepositions merge: zumal...") == []
    assert leaked_words("zu dem", "zum", "Use zum here.") == ["zum"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ich gehe heute ins Kino.", 5),
        ("", 0),
        ("   \n\t ", 0),
        ("Tu viens ? Je pars !", 4),
        ("Il a dit : « Bonjour » ; puis il est parti.", 8),
        ("L'homme est peut-être là.", 4),
        ("J'ai vu qu'il était parti.", 5),
        ("Ich gehe ?zu den? Bahnhof.", 5),
        ("Je parle ?au? professeur.", 4),
        ("Alors – bon … on y va.", 5),
        ("Ich habe 3 Katzen.", 4),
        ("Zeile eins\nZeile zwei", 4),
    ],
)
def test_count_words(text: str, expected: int):
    assert count_words(text) == expected
