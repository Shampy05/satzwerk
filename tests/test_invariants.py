"""Every pedagogical invariant in AGENTS.md is guarded by a test or is review-only.

A test guards an invariant with `@pytest.mark.invariant(n)` (several numbers are
allowed). The scan reads the test files rather than the collected tests, so it
gives the same answer when only part of the suite runs.
"""

import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

REVIEW_ONLY = {
    7: "Feedback only after submission is a property of the demo page's flow.",
}


def _invariants() -> set[int]:
    text = (ROOT / "AGENTS.md").read_text()
    section = text.split("## Pedagogical invariants", 1)[1].split("\n## ", 1)[0]
    return {int(n) for n in re.findall(r"^(\d+)\. \*\*", section, re.MULTILINE)}


def _is_invariant_mark(node: ast.expr) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "invariant"
        and isinstance(node.func.value, ast.Attribute)
        and node.func.value.attr == "mark"
    )


def _marked() -> dict[int, list[str]]:
    marked: dict[int, list[str]] = {}
    for path in sorted((ROOT / "tests").rglob("test_*.py")):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if not isinstance(
                node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
            ):
                continue
            for decorator in node.decorator_list:
                if not _is_invariant_mark(decorator):
                    continue
                assert isinstance(decorator, ast.Call)
                for arg in decorator.args:
                    assert isinstance(arg, ast.Constant), (path, node.name)
                    assert isinstance(arg.value, int), (path, node.name)
                    marked.setdefault(arg.value, []).append(
                        f"{path.relative_to(ROOT)}::{node.name}"
                    )
    return marked


def test_agents_md_lists_the_invariants():
    assert _invariants() == set(range(1, len(_invariants()) + 1))


def test_every_invariant_is_tested_or_review_only():
    missing = _invariants() - set(_marked()) - set(REVIEW_ONLY)
    assert not missing, f"Invariants with no marked test: {sorted(missing)}"


def test_marks_name_only_real_invariants():
    unknown = set(_marked()) - _invariants()
    assert not unknown, f"Marks for invariants AGENTS.md doesn't list: {unknown}"


def test_a_review_only_invariant_has_no_marked_test():
    both = set(REVIEW_ONLY) & set(_marked())
    assert not both, f"Marked but listed as review-only: {sorted(both)}"
