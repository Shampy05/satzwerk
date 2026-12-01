import pytest

from src.ai.constants import Language, PatternCode
from src.ai.nodes import deterministic_evaluator
from src.ai.schema import Analysis, Card
from src.ai.state import State
from src.ai.utils import hypothesis_markers, locate_sentence, split_sentences


def test_evaluator_passes_valid_card():
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Nach festen Präpositionen verlangt das Nomen den Dativ.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is True
    assert result["critique"] == ""


def test_evaluator_catches_non_verbatim_quote():
    card = Card(
        quote="zu dem Bahnhof",  # Not verbatim in draft ("zu den Bahnhof")
        pattern_code=PatternCode.KAS_PREP,
        explanation="Dativ ist erforderlich.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "Quote was not found verbatim" in result["critique"]


def test_evaluator_catches_leaked_correction():
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Du musst stattdessen zum Bahnhof verwenden.",  # Leaked!
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "leaked the answer 'zum Bahnhof'" in result["critique"]


def test_evaluator_catches_noop_correction():
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Hier liegt ein Fehler vor.",
        correction="zu den Bahnhof",  # Identity / No-op!
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "identical to the quote" in result["critique"]


def test_evaluator_accumulates_critiques_across_cards():
    card1 = Card(
        quote="halluziniert",  # Non-verbatim
        pattern_code=PatternCode.ORTH,
        explanation="Rechtschreibung anpassen.",
        correction="richtig",
    )
    card2 = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Nimm zum Bahnhof.",  # Leaked!
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card1, card2], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "Card 1" in result["critique"]
    assert "Card 2" in result["critique"]


def test_split_sentences_ignores_inline_hypothesis_markers():
    draft = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit. Morgen bleibe ich zu Hause!"
    sentences = split_sentences(draft)
    assert len(sentences) == 2
    assert sentences[0] == "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit."
    assert sentences[1] == "Morgen bleibe ich zu Hause!"


def test_locate_sentence_with_inline_markers_and_multiple_sentences():
    draft = "Ich gehe ?zu den? Bahnhof, weil ich habe keine Zeit. Gestern ich habe gearbeitet."
    assert locate_sentence(draft, "?zu den? Bahnhof") == 0
    assert locate_sentence(draft, "weil ich habe keine Zeit") == 0
    assert locate_sentence(draft, "Gestern ich habe") == 1


@pytest.mark.parametrize("space", [" ", " ", " "])
def test_split_sentences_handles_french_spaced_question_marks(space):
    # French typography puts a (often non-breaking) space before '?', so a
    # spaced '?' ends a sentence and never opens a hypothesis marker.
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


def test_locate_sentence_with_french_spaced_question_marks():
    draft = "Tu viens ? Je pense ?que? oui. Il est parti."
    assert locate_sentence(draft, "?que? oui") == 1
    assert locate_sentence(draft, "Il est parti") == 2


def test_evaluator_passes_valid_french_card():
    card = Card(
        quote="?à le? cinéma",
        pattern_code=PatternCode.FR_PREP,
        explanation="The preposition 'à' must contract with the masculine singular definite article.",
        correction="au cinéma",
    )
    state: State = {
        "draft": "Je vais ?à le? cinéma ce soir.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
        "language": Language.FR,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is True
    assert result["critique"] == ""


def test_evaluator_rejects_cross_language_taxonomy_code():
    card = Card(
        quote="?à le? cinéma",
        pattern_code=PatternCode.KAS_PREP,  # German code on a French draft!
        explanation="The preposition 'à' must contract with the masculine singular definite article.",
        correction="au cinéma",
    )
    state: State = {
        "draft": "Je vais ?à le? cinéma ce soir.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 0,
        "language": Language.FR,
    }

    result = deterministic_evaluator(state)
    assert result["is_valid"] is False
    assert "belongs to language 'de'" in result["critique"]


class _RecordingCounter:
    def __init__(self) -> None:
        self.calls: list[tuple[int, dict]] = []

    def add(self, amount: int, attributes: dict) -> None:
        self.calls.append((amount, attributes))


def test_evaluator_records_one_rejection_per_failed_check(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)

    leaky = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Schreib zum Bahnhof.",  # leak
        correction="zum Bahnhof",
    )
    wrong_language_noop = Card(
        quote="Ich gehe",
        pattern_code=PatternCode.FR_PREP,  # French code on a German draft
        explanation="Irrelevant.",
        correction="Ich gehe",  # no-op
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(
            cards=[leaky, wrong_language_noop], confirmed_hypotheses=[]
        ),
        "critique": "",
        "is_valid": False,
        "iterations": 1,
    }

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert sorted(attrs["check"] for _, attrs in counter.calls) == [
        "language",
        "leak",
        "noop",
    ]
    assert all(amount == 1 for amount, _ in counter.calls)
    assert {attrs["language"] for _, attrs in counter.calls} == {"de"}


def test_valid_evaluation_records_no_rejections(monkeypatch):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    card = Card(
        quote="zu den Bahnhof",
        pattern_code=PatternCode.KAS_PREP,
        explanation="Nach festen Präpositionen verlangt das Nomen den Dativ.",
        correction="zum Bahnhof",
    )
    state: State = {
        "draft": "Ich gehe zu den Bahnhof.",
        "analysis": Analysis(cards=[card], confirmed_hypotheses=[]),
        "critique": "",
        "is_valid": False,
        "iterations": 1,
    }

    assert deterministic_evaluator(state)["is_valid"] is True
    assert counter.calls == []


def _state(draft: str, cards: list[Card], confirmed: list[str]) -> State:
    return {
        "draft": draft,
        "analysis": Analysis(cards=cards, confirmed_hypotheses=confirmed),
        "critique": "",
        "is_valid": False,
        "iterations": 1,
        "language": Language.FR,
    }


_A_LE = Card(
    quote="à le",
    pattern_code=PatternCode.FR_PREP,
    explanation="This preposition contracts with the masculine article.",
    correction="au",
)


def test_hypothesis_markers_returns_the_marked_phrases():
    assert hypothesis_markers(
        "Je parle ?au professeur? et ?à le? chef. Tu viens ?"
    ) == [
        "au professeur",
        "à le",
    ]


def test_evaluator_rejects_a_confirmed_hypothesis_the_learner_never_marked(
    monkeypatch,
):
    counter = _RecordingCounter()
    monkeypatch.setattr("src.ai.nodes.evaluator_rejections", counter)
    # Seen live: no markers, yet the erroneous phrase came back "confirmed correct".
    state = _state("Hier je suis allé à le marché.", [_A_LE], ["à le marché"])

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert "à le marché" in result["critique"]
    assert [attrs["check"] for _, attrs in counter.calls] == ["hypothesis"]


def test_evaluator_rejects_a_hypothesis_that_a_card_flags():
    state = _state("Je vais ?à le? marché.", [_A_LE], ["à le"])

    result = deterministic_evaluator(state)

    assert result["is_valid"] is False
    assert "à le" in result["critique"]


@pytest.mark.parametrize("confirmed", [["au professeur"], [" au  professeur "]])
def test_evaluator_accepts_a_marked_correct_hypothesis(confirmed: list[str]):
    state = _state(
        "Je parle ?au professeur? parce que j'ai une question.", [], confirmed
    )

    result = deterministic_evaluator(state)

    assert result["is_valid"] is True


def _card(quote: str, code: PatternCode, correction: str) -> Card:
    return Card(
        quote=quote,
        pattern_code=code,
        explanation="Look at this part again.",
        correction=correction,
    )


PARROT = "Ich denke, dass deine parrot einen Spy könnte sein."
GAP = _card("parrot", PatternCode.WORTW, "Papagei")


def _german(cards: list[Card]) -> State:
    state = _state(PARROT, cards, [])
    state["language"] = Language.DE
    return state


def test_evaluator_rejects_a_card_that_depends_on_a_vocabulary_gap():
    # Invariant 10: the gap has no gender, so 'deine parrot' can't be ART-GEN.
    cards = [GAP, _card("deine parrot", PatternCode.ART_GEN, "dein Papagei")]
    result = deterministic_evaluator(_german(cards))
    assert result["is_valid"] is False
    assert "already has its own `WORTW` card" in result["critique"]


def test_evaluator_rejects_a_second_word_choice_card_for_the_same_gap():
    draft = "Hier, j'ai vu un squirrel dans le parc."
    cards = [
        _card("squirrel", PatternCode.FR_LEX, "écureuil"),
        _card("j'ai vu un squirrel", PatternCode.FR_LEX, "j'ai vu un écureuil"),
    ]
    assert deterministic_evaluator(_state(draft, cards, []))["is_valid"] is False


def test_evaluator_accepts_another_error_that_keeps_the_gap_word():
    cards = [
        GAP,
        _card("einen Spy könnte sein", PatternCode.WO_VF, "einen Spy sein könnte"),
    ]
    assert deterministic_evaluator(_german(cards))["is_valid"] is True
