"""Ratcheting lint rule that bans prose comments across the Python codebase."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import tokenize

SCAN_ROOTS = ("src", "tests", "scripts", "migrations")
EMBEDDED_WEB_FILES = ("src/ai/demo_html.py",)
RATCHET_FILE = pathlib.Path(".comment-ratchet.json")

DIRECTIVE_RE = re.compile(
    r"^#\s*(noqa|pyright:|type:\s*ignore|pragma:\s*no\s*cover|fmt:|ruff:|!)",
    re.IGNORECASE,
)


def find_python_comments(path: pathlib.Path) -> list[tuple[int, str]]:
    """Return (line_number, text) for every non-directive Python comment."""
    found: list[tuple[int, str]] = []
    with path.open("rb") as handle:
        for tok in tokenize.tokenize(handle.readline):
            if tok.type == tokenize.COMMENT and not DIRECTIVE_RE.match(tok.string):
                found.append((tok.start[0], tok.string))
    return found


def find_embedded_web_comments(path: pathlib.Path) -> list[tuple[int, str]]:
    """Return (line_number, text) for HTML/CSS/JS comments embedded in string templates."""
    found: list[tuple[int, str]] = []
    for lineno, line in enumerate(path.read_text().splitlines(), start=1):
        stripped = line.strip()
        if (
            stripped.startswith("//")
            or (stripped.startswith("<!--") and stripped.endswith("-->"))
            or ("/*" in line and "*/" in line)
            or (
                re.search(r"\s//\s", line)
                and "http://" not in line
                and "https://" not in line
            )
        ):
            found.append((lineno, stripped))
    return found


def scan_repository(root: pathlib.Path) -> dict[str, list[tuple[int, str]]]:
    """Scan all Python files under SCAN_ROOTS and return non-empty comment maps."""
    results: dict[str, list[tuple[int, str]]] = {}
    for folder in SCAN_ROOTS:
        base = root / folder
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.py")):
            rel = path.relative_to(root).as_posix()
            comments = find_python_comments(path)
            if rel in EMBEDDED_WEB_FILES:
                comments.extend(find_embedded_web_comments(path))
            if comments:
                results[rel] = sorted(comments)
    return results


def load_ratchet(ratchet_path: pathlib.Path) -> dict[str, int]:
    if not ratchet_path.exists():
        return {}
    data = json.loads(ratchet_path.read_text())
    return {str(k): int(v) for k, v in data.items()}


def save_ratchet(ratchet_path: pathlib.Path, budgets: dict[str, int]) -> None:
    cleaned = {k: v for k, v in sorted(budgets.items()) if v > 0}
    ratchet_path.write_text(json.dumps(cleaned, indent=2, sort_keys=True) + "\n")


def check_ratchet(
    root: pathlib.Path,
    ratchet_path: pathlib.Path,
    *,
    update_ratchet: bool = False,
) -> int:
    actual = scan_repository(root)
    budgets = load_ratchet(ratchet_path)

    violations: list[tuple[str, int, int, list[tuple[int, str]]]] = []
    tightenable: list[tuple[str, int, int]] = []

    all_files = sorted(set(actual) | set(budgets))
    for rel in all_files:
        comments = actual.get(rel, [])
        count = len(comments)
        allowed = budgets.get(rel, 0)
        if count > allowed:
            violations.append((rel, count, allowed, comments))
        elif rel in budgets and (count < allowed or allowed == 0):
            tightenable.append((rel, count, allowed))

    if violations:
        for rel, count, allowed, comments in violations:
            lines = ", ".join(f"L{ln}" for ln, _ in comments[:10])
            suffix = " ..." if len(comments) > 10 else ""
            print(
                f"ERROR: {rel} has {count} comment(s), allowed {allowed} ({lines}{suffix})"
            )
        return 1

    if update_ratchet:
        new_budgets = {rel: len(comments) for rel, comments in actual.items()}
        save_ratchet(ratchet_path, new_budgets)
        print(f"Updated {ratchet_path} ({len(new_budgets)} file(s) remaining).")
        return 0

    if tightenable:
        for rel, count, allowed in tightenable:
            print(
                f"RATCHET: {rel} dropped from {allowed} to {count} comment(s). "
                "Run `uv run python scripts/lint_no_comments.py --update-ratchet`."
            )
        return 1

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Enforce the ratcheting no-comments lint rule."
    )
    parser.add_argument(
        "--update-ratchet",
        action="store_true",
        help="Lower per-file budgets in .comment-ratchet.json (never raises budgets).",
    )
    parser.add_argument(
        "--ratchet-file",
        type=pathlib.Path,
        default=RATCHET_FILE,
        help="Path to the ratchet JSON file.",
    )
    args = parser.parse_args(argv)
    return check_ratchet(
        pathlib.Path.cwd(),
        args.ratchet_file,
        update_ratchet=args.update_ratchet,
    )


if __name__ == "__main__":
    sys.exit(main())
