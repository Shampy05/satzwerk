"""The generator's retry message and the critic's rules."""

from src.ai.constants import Language, PatternCode
from src.ai.prompts import build_critic_messages, build_generator_messages
from src.ai.schema import Analysis, Card, CriticRule
from src.ai.state import Critique

_A_LE = Card(
    quote="à le",
    pattern_code=PatternCode.FR_PREP,
    explanation="This preposition contracts with the masculine article.",
    correction="au",
)


def _card(quote: str, code: PatternCode, correction: str) -> Card:
    return Card(
        quote=quote,
        pattern_code=code,
        explanation="Look at this part again.",
        correction=correction,
    )


def _retry_text(previous: Analysis, critiques: list[Critique]) -> str:
    messages = build_generator_messages(
        draft="Je vais à le marché.",
        critiques=critiques,
        previous_analysis=previous,
        language=Language.FR,
    )
    return str(messages[1].content)


def test_a_retry_after_zero_cards_still_sends_the_critique():
    text = _retry_text(
        Analysis(cards=[], confirmed_hypotheses=[]),
        [Critique(None, "semantic.missed_error", "Missed error in 'à le': FR-PREP")],
    )

    assert "(no cards)" in text
    assert "Missed error in 'à le'" in text


def test_a_retry_names_the_cards_to_keep():
    other = _card("la marché", PatternCode.FR_GEN, "le marché")
    text = _retry_text(
        Analysis(cards=[_A_LE, other], confirmed_hypotheses=[]),
        [Critique(2, "semantic.code", "Use FR-GEN's sibling code.")],
    )

    assert "Keep these cards exactly as they are: Card 1." in text
    assert "Card 2 ('la marché'):\n  - Use FR-GEN's sibling code." in text


def test_the_critic_judges_every_rule_it_can_report():
    messages = build_critic_messages(
        "Je vais à le marché.",
        Analysis(cards=[_A_LE], confirmed_hypotheses=[]),
        Language.FR,
    )
    system, user = (str(m.content) for m in messages)

    assert f"these {len(CriticRule)} rules" in system
    assert f"against the {len(CriticRule)} rules" in user
    for rule in CriticRule:
        assert f"`{rule.value}`:" in system
