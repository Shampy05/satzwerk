import pytest

from evals.golden import Case, Forbidden, Label, Tier
from evals.scoring import Outcome, classify, percentile, score_run, summarise
from src.ai.constants import CEFRLevel, Language, PatternCode
from src.ai.schema import Analysis, Card

TEXT = "Hier je suis allé à le marché et je ai acheté des pommes à la maison."


def _case(*, exhaustive: bool = True, expected=(), forbidden=()) -> Case:
    return Case(
        id="fr-001",
        language=Language.FR,
        cefr=CEFRLevel.A2,
        text=TEXT,
        source="test",
        exhaustive=exhaustive,
        expected=list(expected),
        forbidden=list(forbidden),
    )


def _label(quote: str, code: PatternCode, tier: Tier = Tier.CERTAIN) -> Label:
    return Label(quote=quote, pattern_code=code, tier=tier, ref="Bescherelle")


def _card(quote: str, code: PatternCode) -> Card:
    return Card(quote=quote, pattern_code=code, explanation="…", correction="fixed")


ART = _label("à le", PatternCode.FR_ART)
CLIT = _label("je ai", PatternCode.FR_ORTH)
MAISON = Forbidden(quote="à la maison", reason="correct French")


@pytest.mark.parametrize(
    ("card", "case", "outcome"),
    [
        (_card("à le", PatternCode.FR_ART), _case(expected=[ART]), Outcome.CORRECT),
        (
            _card("allé à le marché", PatternCode.FR_ART),
            _case(expected=[ART]),
            Outcome.CORRECT,
        ),
        (_card("à le", PatternCode.FR_PREP), _case(expected=[ART]), Outcome.WRONG_CODE),
        (_card("des pommes", PatternCode.FR_PL), _case(expected=[ART]), Outcome.FALSE),
        (
            _card("des pommes", PatternCode.FR_PL),
            _case(exhaustive=False, expected=[ART]),
            Outcome.UNLABELLED,
        ),
        (
            _card("à le", PatternCode.FR_ART),
            _case(expected=[_label("à le", PatternCode.FR_ART, Tier.UNSURE)]),
            Outcome.IGNORED,
        ),
        (
            _card("à le", PatternCode.FR_PREP),
            _case(expected=[_label("à le", PatternCode.FR_ART, Tier.OUT_OF_SCOPE)]),
            Outcome.IGNORED,
        ),
        (
            _card("maison", PatternCode.FR_GEN),
            _case(forbidden=[MAISON]),
            Outcome.FORBIDDEN,
        ),
        (
            _card("pommes à la maison", PatternCode.FR_PREP),
            _case(forbidden=[MAISON]),
            Outcome.FORBIDDEN,
        ),
    ],
)
def test_classify(card, case, outcome):
    assert classify(card, case)[0] is outcome


def test_a_forbidden_span_only_covers_its_codes():
    rule = Forbidden(
        quote="à la maison", pattern_codes=[PatternCode.FR_GEN], reason="gap"
    )
    case = _case(exhaustive=False, forbidden=[rule])

    assert classify(_card("maison", PatternCode.FR_GEN), case) == (
        Outcome.FORBIDDEN,
        "gap",
    )
    assert classify(_card("maison", PatternCode.FR_LEX), case)[0] is Outcome.UNLABELLED


def test_a_forbidden_span_wins_over_a_label():
    case = _case(
        expected=[_label("à la maison", PatternCode.FR_PREP)], forbidden=[MAISON]
    )

    assert (
        classify(_card("à la maison", PatternCode.FR_PREP), case)[0]
        is Outcome.FORBIDDEN
    )


def test_wrong_code_names_the_labelled_code():
    case = _case(expected=[ART])

    assert classify(_card("à le", PatternCode.FR_PREP), case) == (
        Outcome.WRONG_CODE,
        "labelled FR-ART",
    )


def test_score_run_counts_found_and_missed_certain_labels():
    unsure = _label("des pommes", PatternCode.FR_PL, Tier.UNSURE)
    case = _case(expected=[ART, CLIT, unsure])
    analysis = Analysis(
        cards=[_card("à le", PatternCode.FR_ART)], confirmed_hypotheses=[]
    )

    result = score_run(case, analysis, status="ok", iterations=1, seconds=2.0)

    assert result.labels_total == 2
    assert result.labels_found == 1
    assert result.missed == ["je ai"]


def test_a_failed_run_finds_nothing():
    result = score_run(
        _case(expected=[ART]), None, status="failed", iterations=3, seconds=9.0
    )

    assert result.cards == []
    assert result.missed == ["à le"]


def test_summarise_pools_runs():
    case = _case(expected=[ART, CLIT], forbidden=[MAISON])
    good = Analysis(
        cards=[_card("à le", PatternCode.FR_ART), _card("je ai", PatternCode.FR_ORTH)],
        confirmed_hypotheses=[],
    )
    bad = Analysis(
        cards=[
            _card("à le", PatternCode.FR_PREP),
            _card("maison", PatternCode.FR_GEN),
            _card("des pommes", PatternCode.FR_PL),
        ],
        confirmed_hypotheses=[],
    )
    runs = [
        score_run(case, good, status="ok", iterations=1, seconds=4.0),
        score_run(case, bad, status="degraded", iterations=3, seconds=10.0),
        score_run(case, None, status="failed", iterations=3, seconds=30.0),
    ]

    summary = summarise(runs)

    assert (summary.correct, summary.wrong_code, summary.false) == (2, 1, 1)
    assert summary.forbidden_hits == 1
    assert summary.judged == 5
    assert summary.precision == pytest.approx(2 / 5)
    assert summary.recall == pytest.approx(2 / 6)
    assert (summary.degraded, summary.failed) == (1, 1)
    assert summary.latency_p95 == 10.0
    assert summary.mean_iterations == pytest.approx(7 / 3)


def test_unlabelled_cards_stay_out_of_precision():
    case = _case(exhaustive=False, expected=[ART])
    analysis = Analysis(
        cards=[
            _card("à le", PatternCode.FR_ART),
            _card("des pommes", PatternCode.FR_PL),
        ],
        confirmed_hypotheses=[],
    )

    summary = summarise(
        [score_run(case, analysis, status="ok", iterations=1, seconds=1.0)]
    )

    assert summary.precision == 1.0
    assert summary.unlabelled == 1


def test_no_judged_cards_means_no_precision():
    summary = summarise([])

    assert summary.precision is None
    assert summary.recall is None


@pytest.mark.parametrize(
    ("values", "p", "expected"),
    [
        ([], 50, None),
        ([3.0], 95, 3.0),
        ([1.0, 2.0, 3.0, 4.0], 50, 2.0),
        ([1.0, 2.0, 3.0, 4.0], 95, 4.0),
    ],
)
def test_percentile_is_nearest_rank(values, p, expected):
    assert percentile(values, p) == expected
