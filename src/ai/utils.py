import re

# A hypothesis marker hugs its content: `?zu den?`. Requiring non-space right
# inside both '?'s keeps French spaced punctuation ("Tu viens ? Je…") from
# being read as a marker.
_HYPOTHESIS_MARKER = re.compile(r"(?<!\S)\?(?=[^\s.!?])[^.!?\n]*?(?<=\S)\?")


def hypothesis_markers(text: str) -> list[str]:
    """The phrases a learner marked as hypotheses, without their '?'s."""
    return [m.group(0)[1:-1] for m in _HYPOTHESIS_MARKER.finditer(text)]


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


# A token counts as a word if it holds a letter or digit, so spaced French
# punctuation ("Tu viens ?", "« Bonjour »") and stray dashes don't count.
_HAS_LETTER_OR_DIGIT = re.compile(r"[^\W_]")


def count_words(text: str) -> int:
    """The word count behind Errors per 100 words (learning plan L4, L5).

    Whitespace-separated tokens that hold a letter or digit. An elided or
    hyphenated form (*l'homme*, *peut-être*) is one word, and the '?'s of a
    hypothesis marker sit on its words, so they add none. Every carryover rate
    depends on this definition: changing it needs an Analyzer version bump.
    """
    return sum(1 for token in text.split() if _HAS_LETTER_OR_DIGIT.search(token))
