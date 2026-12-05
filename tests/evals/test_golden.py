import json

import pytest

from evals.golden import GoldenSetError, load_golden, parse_golden


def _case(**overrides) -> dict:
    case = {
        "id": "fr-001",
        "language": "fr",
        "cefr": "A2",
        "text": "Je suis allé à le marché.",
        "source": "test",
        "exhaustive": True,
        "expected": [
            {
                "quote": "à le",
                "pattern_code": "FR-ART",
                "tier": "certain",
                "ref": "Bescherelle §1",
            }
        ],
    }
    return case | overrides


def _line(**overrides) -> str:
    return json.dumps(_case(**overrides), ensure_ascii=False)


def test_a_valid_case_loads():
    [case] = parse_golden([_line(), ""])

    assert case.id == "fr-001"
    assert case.expected[0].quote == "à le"


def test_the_committed_golden_set_loads():
    assert load_golden()


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        (
            {
                "expected": [
                    {
                        "quote": "a le",
                        "pattern_code": "FR-ART",
                        "tier": "certain",
                        "ref": "x",
                    }
                ]
            },
            "'a le' is not in the text",
        ),
        (
            {
                "expected": [
                    {
                        "quote": "à le",
                        "pattern_code": "ART-GEN",
                        "tier": "certain",
                        "ref": "x",
                    }
                ]
            },
            "ART-GEN is not a fr code",
        ),
        (
            {
                "expected": [
                    {"quote": "à le", "pattern_code": "FR-ART", "tier": "certain"}
                ]
            },
            "needs a ref",
        ),
        (
            {"forbidden": [{"quote": "chez moi", "reason": "false Card"}]},
            "'chez moi' is not in the text",
        ),
        (
            {
                "forbidden": [
                    {"quote": "marché", "pattern_codes": ["WO-V2"], "reason": "x"}
                ]
            },
            "WO-V2 is not a fr code",
        ),
        (
            {"exhaustive": False, "expected": []},
            "nothing to score",
        ),
        (
            {
                "expected": [
                    {"quote": "à le", "pattern_code": "FR-XYZ", "tier": "certain"}
                ]
            },
            "'FR-XYZ' is not a pattern code",
        ),
        ({"tier": "certain"}, "Extra inputs"),
    ],
)
def test_bad_labels_are_reported_with_their_line(overrides, problem):
    with pytest.raises(GoldenSetError) as error:
        parse_golden([_line(), _line(id="fr-002", **overrides)])

    assert "line 2" in str(error.value)
    assert problem in str(error.value)


def test_a_clean_exhaustive_case_needs_no_labels():
    [case] = parse_golden([_line(text="Je suis allé au marché.", expected=[])])

    assert case.exhaustive and not case.expected


def test_unsure_labels_need_no_ref():
    label = {"quote": "à le", "pattern_code": "FR-ART", "tier": "unsure"}

    [case] = parse_golden([_line(expected=[label])])

    assert case.expected[0].ref is None


def test_every_problem_is_reported_at_once():
    with pytest.raises(GoldenSetError) as error:
        parse_golden(["{not json", _line(), _line()])

    message = str(error.value)
    assert "line 1" in message
    assert "duplicate id 'fr-001'" in message
