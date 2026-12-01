"""Stamp ANALYZER_VERSION with a fingerprint of what decides the Cards (`make stamp`).

The fingerprint covers the generator, critic and retry prompts in every
language, the default models, reasoning effort and iteration limit, and
`count_words` over fixed texts. `tests/ai/test_analyzer_stamp.py` fails when the
fingerprint changes and the version doesn't, so a prompt edit can't quietly
serve or record Cards under the old version.

After a change, either bump ANALYZER_VERSION and run `make stamp`, or, if the
change can't affect which Cards are produced, run `make stamp` alone. Changes
to the evaluator's Python code aren't fingerprinted: bump those by hand.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

from src.ai.constants import ANALYZER_VERSION, CEFRLevel, Language, PatternCode
from src.ai.prompts import (
    build_critic_messages,
    build_generator_messages,
    get_critic_system_prompt,
    get_system_prompt,
)
from src.ai.schema import Analysis, Card
from src.ai.state import Critique
from src.ai.utils import count_words
from src.config import Settings

ROOT = Path(__file__).resolve().parent.parent
STAMP = ROOT / "src" / "ai" / "analyzer.stamp"

SETTINGS = (
    "OPENAI_LLM_MODEL",
    "CRITIC_LLM_MODEL",
    "LLM_REASONING_EFFORT",
    "AI_MAX_ITERATIONS",
)

WORD_COUNT_TEXTS = (
    "Ich gehe heute ins Kino.",
    "Tu viens ? Je pars !",
    "Il a dit : « Bonjour » ; puis il est parti.",
    "L'homme est peut-être là.",
    "Ich gehe ?zu den? Bahnhof.",
    "Alors – bon … on y va.",
    "Ich habe 3 Katzen.",
)

_DRAFT = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit."
_ANALYSIS = Analysis(
    cards=[
        Card(
            quote="weil ich habe keine Zeit",
            pattern_code=PatternCode.WO_VF,
            explanation="In a clause with weil, the finite verb goes last.",
            correction="weil ich keine Zeit habe",
        ),
        Card(
            quote="zu den Bahnhof",
            pattern_code=PatternCode.KAS_PREP,
            explanation="This preposition always takes one case.",
            correction="zum Bahnhof",
        ),
    ],
    confirmed_hypotheses=[],
)
_CRITIQUES = [
    Critique(2, "leak", "The explanation gives the answer away."),
    Critique(None, "semantic.missed_error", "Missed error in 'x'."),
]


def _parts() -> list[str]:
    parts = [f"{name}={Settings.model_fields[name].default}" for name in SETTINGS]
    parts += [f"count_words({t!r})={count_words(t)}" for t in WORD_COUNT_TEXTS]
    for language in Language:
        first = build_generator_messages(_DRAFT, None, None, CEFRLevel.B1, language)
        retry = build_generator_messages(
            _DRAFT, _CRITIQUES, _ANALYSIS, CEFRLevel.B1, language
        )
        critic = build_critic_messages(_DRAFT, _ANALYSIS, language)
        parts += [get_system_prompt(language), get_critic_system_prompt(language)]
        parts += [str(messages[-1].content) for messages in (first, retry, critic)]
    return parts


def fingerprint() -> str:
    digest = hashlib.sha256()
    for part in _parts():
        digest.update(part.encode() + b"\0")
    return digest.hexdigest()


def stamp_line() -> str:
    return f"{ANALYZER_VERSION} {fingerprint()}"


def read_stamp() -> tuple[int, str]:
    version, digest = STAMP.read_text().split()
    return int(version), digest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail if the stamp is out of date"
    )
    args = parser.parse_args(argv)
    if args.check:
        if STAMP.exists() and STAMP.read_text().strip() == stamp_line():
            return 0
        print(
            "src/ai/analyzer.stamp is out of date. See `make stamp`.", file=sys.stderr
        )
        return 1
    STAMP.write_text(stamp_line() + "\n")
    print(f"Stamped ANALYZER_VERSION {ANALYZER_VERSION}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
