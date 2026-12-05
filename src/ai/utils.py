import re

from src.ai.constants import DETERMINERS, Language

_HYPOTHESIS_MARKER = re.compile(r"(?<!\S)\?(?=[^\s.!?])[^.!?\n]*?(?<=\S)\?")


def hypothesis_markers(text: str) -> list[str]:
    """The phrases a learner marked as hypotheses, without their '?'s."""
    return [inner for _, _, inner in hypothesis_marker_spans(text)]


def hypothesis_marker_spans(text: str) -> list[tuple[int, int, str]]:
    """Each marker's (start, end) in the text, '?'s included, and its phrase."""
    return [
        (m.start(), m.end(), m.group(0)[1:-1])
        for m in _HYPOTHESIS_MARKER.finditer(text)
    ]


_QUOTATION = re.compile(r'"[^"\n]+"|«[^»\n]+»|“[^”\n]+”|„[^“”\n]+[“”]|»[^«\n]+«')


def quotation_spans(text: str) -> list[tuple[int, int]]:
    """Each quotation's (start, end) in the text, its quotation marks included.

    Straight double quotes, guillemets (« … », » … «) and curly quotes („ … “,
    “ … ”). Single quotes are left out: they are apostrophes in *l'école*.
    """
    return [(m.start(), m.end()) for m in _QUOTATION.finditer(text)]


def inside_quotation(text: str, quote: str) -> bool:
    """Whether every occurrence of the quote sits inside a quotation (L39)."""
    spans = quote_spans(text, quote.strip())
    quotations = quotation_spans(text)
    return bool(spans) and all(
        any(qs <= s and e <= qe for qs, qe in quotations) for s, e in spans
    )


def quote_spans(text: str, quote: str) -> list[tuple[int, int]]:
    """Every (start, end) at which the quote occurs in the text."""
    if not quote:
        return []
    spans: list[tuple[int, int]] = []
    start = text.find(quote)
    while start != -1:
        spans.append((start, start + len(quote)))
        start = text.find(quote, start + 1)
    return spans


_WORD = re.compile(r"[^\W_]+")


def words(text: str) -> list[str]:
    """Lower-cased word tokens: *l'école* is 'l', 'école'; punctuation is dropped."""
    return [w.lower() for w in _WORD.findall(text)]


def leaked_words(quote: str, correction: str, explanation: str) -> list[str]:
    """What an Explanation (L4) gives away of its Correction (L5).

    The answer is the words the Correction adds to the quote, so those must not
    appear in the Explanation as whole words. A Correction that only reorders
    the quote (word order) or only changes case adds no words; for those the
    whole Correction must not appear as a phrase, case-insensitively for a
    reorder and case-sensitively for a change of case.
    """
    quote_words = words(quote)
    correction_words = words(correction)
    explanation_words = words(explanation)

    added = [w for w in dict.fromkeys(correction_words) if w not in set(quote_words)]
    if added:
        return [w for w in added if w in set(explanation_words)]

    if not correction_words:
        return []
    if correction_words == quote_words:
        tokens = _WORD.findall(correction)
        if _contains_phrase(_WORD.findall(explanation), tokens):
            return [" ".join(tokens)]
        return []
    if _contains_phrase(explanation_words, correction_words):
        return [" ".join(correction_words)]
    return []


def moves_a_word(quote: str, correction: str) -> bool:
    """Whether the Correction moves a word of the quote to another place.

    The words both share at either end are set aside, and what is left of each
    is the stretch that changed. A word in both stretches has moved, even if it
    also changed form nearby (*weil ich gehen nach Hause* → *weil ich nach
    Hause gehe*). A Correction that only rewrites words where they stand
    (*geht ich* → *gehe ich*), or only adds or drops words, moves nothing. Two
    separate rewrites with an unchanged word between them also count as a
    move, so the `order` Check errs toward letting a Card through.
    """
    quote_words = words(quote)
    correction_words = words(correction)
    shortest = min(len(quote_words), len(correction_words))
    prefix = 0
    while prefix < shortest and quote_words[prefix] == correction_words[prefix]:
        prefix += 1
    suffix = 0
    while (
        suffix < shortest - prefix
        and quote_words[-1 - suffix] == correction_words[-1 - suffix]
    ):
        suffix += 1
    removed = quote_words[prefix : len(quote_words) - suffix]
    added = correction_words[prefix : len(correction_words) - suffix]
    return not set(removed).isdisjoint(added)


def changes_a_determiner(quote: str, correction: str, language: Language) -> bool:
    """Whether the Correction changes, adds or drops a determiner of the quote.

    *la marché* → *le marché* does; *la semaine dernier* → *la semaine
    dernière* only changes the adjective, and *Je aime* → *J'aime* only elides
    a pronoun. Words are compared as `words` splits them, so *l'* is "l".
    """
    determiners = DETERMINERS[language]
    return [w for w in words(quote) if w in determiners] != [
        w for w in words(correction) if w in determiners
    ]


def _contains_phrase(haystack: list[str], phrase: list[str]) -> bool:
    n = len(phrase)
    return any(haystack[i : i + n] == phrase for i in range(len(haystack) - n + 1))


def split_sentences(text: str) -> list[str]:
    """Splits a draft on sentence boundaries (. ! ?), ignoring inline ?...? hypothesis markers."""
    masked = _HYPOTHESIS_MARKER.sub(lambda m: "_" * len(m.group(0)), text)
    spans = [m.end() for m in re.finditer(r"(?<=[.!?])\s+", masked)]
    bounds = [0, *spans, len(text)]
    return [
        text[bounds[i] : bounds[i + 1]].strip()
        for i in range(len(bounds) - 1)
        if text[bounds[i] : bounds[i + 1]].strip()
    ]


def locate_sentence(text: str, quote: str) -> int:
    """Return the 0-indexed sentence of the draft that contains the quote."""
    sentences = split_sentences(text=text)
    for idx, sentence in enumerate(sentences):
        if quote in sentence:
            return idx
    return 0


_HAS_LETTER_OR_DIGIT = re.compile(r"[^\W_]")


def count_words(text: str) -> int:
    """The word count behind Errors per 100 words (learning plan L4, L5).

    Whitespace-separated tokens that hold a letter or digit. An elided or
    hyphenated form (*l'homme*, *peut-être*) is one word, and the '?'s of a
    hypothesis marker sit on its words, so they add none. Every carryover rate
    depends on this definition: changing it needs an Analyzer version bump.
    """
    return sum(1 for token in text.split() if _HAS_LETTER_OR_DIGIT.search(token))


def same_error(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """Whether two (pattern code, quote) Cards point at the same Error.

    The LLM often quotes one Error with a different span in consecutive
    Submissions ("weil ich habe keine Zeit", then "ich habe keine Zeit"), so
    one quote containing the other counts as the same Error. It is still an
    exact substring check, with no fuzzy matching.
    """
    (code_a, quote_a), (code_b, quote_b) = a, b
    quote_a, quote_b = quote_a.strip(), quote_b.strip()
    return code_a == code_b and (quote_a in quote_b or quote_b in quote_a)
