"""Sentence splitting, hypothesis markers, the leak check and the word count.

The word count is behind Errors per 100 words (learning plan L4, L5). Changing it
shifts every carryover rate, so each case is pinned.
"""

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from src.ai.constants import Language, PatternCode
from src.ai.schema import Card
from src.ai.utils import (
    changes_a_determiner,
    count_words,
    hypothesis_markers,
    inside_quotation,
    leaked_words,
    locate_sentence,
    moves_a_word,
    split_sentences,
    words,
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
@pytest.mark.parametrize(
    ("text", "quote"),
    [
        ('avec leurs "flat whites" le matin', "flat whites"),
        ("avec leurs « flat whites » le matin", "flat whites"),
        ("mit ihren „flat whites“ am Morgen", "flat whites"),
        ("with “flat whites” today", "flat whites"),
        ('avec leurs "flat whites" le matin', '"flat whites"'),
    ],
)
def test_a_quote_inside_quotation_marks_is_inside_a_quotation(text: str, quote: str):
    assert inside_quotation(text, quote)


@pytest.mark.parametrize(
    ("text", "quote"),
    [
        ("avec leurs flat whites le matin", "flat whites"),
        ('leurs "flat whites" et mes flat whites', "flat whites"),
        ('avec leurs "flat whites" le matin', 'leurs "flat whites"'),
        ("l'école et l'opportunité", "opportunité"),
        ('un "café" et un squirrel', "squirrel"),
        ("avec leurs flat whites", "absent"),
    ],
)
def test_a_quote_outside_quotation_marks_is_not(text: str, quote: str):
    assert not inside_quotation(text, quote)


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


@pytest.mark.parametrize(
    ("quote", "correction", "moved"),
    [
        ("geht ich zu ein Café", "gehe ich zu ein Café", False),
        ("Dann ich nach Hause", "Dann gehe ich nach Hause", False),
        ("Gestern ich habe gegessen", "Gestern habe ich gegessen", True),
        ("weil ich bin müde", "weil ich müde bin", True),
        ("weil ich gehen nach Haus", "weil ich nach Hause gehe", True),
        ("ich habe gegesst Pizza", "ich habe Pizza gegessen", True),
        ("geht ich zu ein Café", "ging ich zu einem Café", True),
    ],
)
def test_moves_a_word(quote: str, correction: str, moved: bool):
    assert moves_a_word(quote, correction) is moved


@pytest.mark.parametrize(
    ("language", "quote", "correction", "changed"),
    [
        (Language.FR, "la semaine dernier", "la semaine dernière", False),
        (Language.FR, "une maison grand", "une maison grande", False),
        (Language.FR, "la marché", "le marché", True),
        (Language.FR, "la arbre", "l'arbre", True),
        (Language.FR, "Je aime", "J'aime", False),
        (Language.FR, "pas des pommes", "pas de pommes", True),
        (Language.FR, "au maison", "à la maison", True),
        (Language.FR, "un maison grand", "une maison grande", True),
        (Language.DE, "der guter Mann", "der gute Mann", False),
        (Language.DE, "der Mädchen", "das Mädchen", True),
        (Language.DE, "meine Hund", "mein Hund", True),
        (Language.DE, "Ich habe Hund", "Ich habe einen Hund", True),
    ],
)
def test_changes_a_determiner(
    language: Language, quote: str, correction: str, changed: bool
):
    assert changes_a_determiner(quote, correction, language) is changed


_tokens = st.lists(st.sampled_from("abcdefgh"), max_size=4)


@given(_tokens, _tokens, _tokens, st.lists(st.sampled_from("uvwxyz"), max_size=3))
def test_rewriting_one_stretch_in_place_moves_nothing(
    before: list[str], old: list[str], after: list[str], new: list[str]
):
    quote = " ".join(before + old + after)
    correction = " ".join(before + new + after)
    assert not moves_a_word(quote, correction)


@given(
    _tokens,
    st.lists(st.sampled_from("abcdefgh"), min_size=1, max_size=4),
    _tokens,
)
def test_moving_a_word_across_others_is_a_move(
    before: list[str], crossed: list[str], after: list[str]
):
    mover = "z"
    quote = " ".join(before + [mover] + crossed + after)
    correction = " ".join(before + crossed + [mover] + after)
    assert moves_a_word(quote, correction)
    assert moves_a_word(correction, quote)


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


_word = st.text(st.characters(categories=["L"]), min_size=1, max_size=8)
_end = st.sampled_from([".", "!", "?", " ?", "\u00a0?", "\u202f?"])
_gap = st.sampled_from([" ", "  ", "\n", " \n "])


@st.composite
def _sentence(draw: st.DrawFn) -> str:
    """Words ending in . ! or ?, sometimes with a ?marker? that isn't the last word."""
    ws = draw(st.lists(_word, min_size=1, max_size=6))
    if len(ws) > 1 and draw(st.booleans()):
        start = draw(st.integers(0, len(ws) - 2))
        stop = draw(st.integers(start + 1, len(ws) - 1))
        ws = [*ws[:start], "?" + " ".join(ws[start:stop]) + "?", *ws[stop:]]
    return " ".join(ws) + draw(_end)


@st.composite
def _draft(draw: st.DrawFn) -> list[str]:
    return draw(st.lists(_sentence(), min_size=1, max_size=5))


class TestSentenceProperties:
    @pytest.mark.invariant(9)
    @given(sentences=_draft(), gap=_gap)
    def test_split_sentences_returns_the_sentences_it_was_built_from(
        self, sentences: list[str], gap: str
    ):
        assert split_sentences(gap.join(sentences)) == sentences

    @pytest.mark.invariant(5)
    @given(sentences=_draft(), gap=_gap, data=st.data())
    def test_locate_sentence_finds_the_sentence_a_quote_comes_from(
        self, sentences: list[str], gap: str, data: st.DataObject
    ):
        i = data.draw(st.integers(0, len(sentences) - 1))
        sentence = sentences[i]
        start = data.draw(st.integers(0, len(sentence) - 1))
        quote = sentence[start : data.draw(st.integers(start + 1, len(sentence)))]
        assume(not any(quote in earlier for earlier in sentences[:i]))

        assert locate_sentence(gap.join(sentences), quote) == i


_vocab = st.sampled_from(["weil", "ich", "bin", "müde", "zum", "zu", "dem", "Haus"])
_phrase = st.lists(_vocab, min_size=1, max_size=5).map(" ".join)


class TestLeakProperties:
    @pytest.mark.invariant(2)
    @given(quote=_phrase, correction=_phrase, explanation=_phrase)
    def test_only_the_corrections_words_can_leak(
        self, quote: str, correction: str, explanation: str
    ):
        allowed = {*words(correction), " ".join(words(correction)), correction}
        assert set(leaked_words(quote, correction, explanation)) <= allowed

    @pytest.mark.invariant(2)
    @given(quote=_phrase, correction=_phrase, data=st.data())
    def test_every_added_word_in_the_explanation_is_reported(
        self, quote: str, correction: str, data: st.DataObject
    ):
        added = [w for w in words(correction) if w not in words(quote)]
        assume(added)
        word = data.draw(st.sampled_from(added))

        assert word in leaked_words(quote, correction, f"Think about {word} here.")

    @given(quote=_phrase, correction=_phrase)
    def test_an_explanation_sharing_no_word_with_the_correction_leaks_nothing(
        self, quote: str, correction: str
    ):
        assert leaked_words(quote, correction, "Look at the verb position.") == []
