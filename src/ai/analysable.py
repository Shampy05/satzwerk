"""The Unanalysable submission gate (learning plan L28).

A Submission is turned away before any LLM call when it is too short, or when
almost none of its words are function words of the Draft's language. Every
real attempt, however rough, is full of them (*ich, ist, und* / *je, est, pas*),
while English, the other target language and keyboard mashing have almost
none. The gate never judges whether a Draft follows its Writing Task.

The lists leave out words that are also common English words (*in, was, will,
an, am* / *a, on, son, me*, and the contraction fragments *s, t, m, d*), and
words the two languages share (*du*, *des*, *es*), so neither English nor the
other language passes by accident. A rejection records nothing, so these
values don't touch carryover and changing them needs no Analyzer version bump.
"""

from typing import Literal

from src.ai.constants import Language
from src.ai.utils import count_words, words

UnanalysableReason = Literal["too_short", "wrong_language"]

MIN_WORDS = 3
"""Fewer words than this is too short to hold a sentence worth checking."""

MIN_FUNCTION_WORD_SHARE = 0.10
"""A starting guess, to be tuned against the golden set (L19)."""


def _word_list(block: str) -> frozenset[str]:
    """A whitespace-separated block of words, kept readable as running text."""
    return frozenset(block.split())


FUNCTION_WORDS: dict[Language, frozenset[str]] = {
    Language.DE: _word_list(
        """
        der die das den dem ein eine einen einem einer eines
        kein keine keinen keinem keiner
        ich er sie es wir ihr mich mir dich dir ihn ihm uns euch ihnen sich
        mein meine meinen meinem meiner dein deine deinen deinem deiner
        sein seine seinen seinem seiner unser unsere euer eure
        bin bist ist sind seid waren habe hast haben habt hatte hatten
        wird werden wurde kann kannst können muss musst müssen
        möchte willst soll darf
        und oder aber weil dass wenn als ob denn dann
        mit von zu zum zur auf für bei nach aus im ins vom um über durch
        gegen ohne nicht auch sehr noch schon ja nein nur wie wo wer
        """
    ),
    Language.FR: _word_list(
        """
        le la les l un une de au aux
        je j tu il elle nous vous ils elles te se lui leur leurs y en
        ce c cet cette ces mon ma mes ton ta tes sa ses notre nos votre vos
        ne n pas est suis sommes êtes sont ai avons avez ont était va vais
        et ou mais que qu qui dans sur pour avec sans chez à parce quand
        comme très aussi si ça où
        """
    ),
}


def unanalysable_reason(text: str, language: Language) -> UnanalysableReason | None:
    """Why this text can't be analysed as a Draft in `language`, or None.

    Hypothesis markers don't matter: their '?'s are neither words nor part of one.
    """
    if count_words(text) < MIN_WORDS:
        return "too_short"
    tokens = words(text)
    function_words = FUNCTION_WORDS[language]
    share = sum(1 for token in tokens if token in function_words) / len(tokens)
    if share < MIN_FUNCTION_WORD_SHARE:
        return "wrong_language"
    return None
