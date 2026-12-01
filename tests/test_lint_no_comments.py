import json
import pathlib

from scripts.lint_no_comments import (
    check_ratchet,
    find_embedded_web_comments,
    find_python_comments,
)


def test_python_scanner_ignores_directives_and_strings(tmp_path: pathlib.Path):
    sample = tmp_path / "sample.py"
    sample.write_text(
        'URL = "https://example.com/#anchor"\n'
        "x = 1  # noqa: F401\n"
        "y = 2  # pyright: ignore[reportCallIssue]\n"
        "z = 3  # real comment\n"
    )
    found = find_python_comments(sample)
    assert found == [(4, "# real comment")]


def test_embedded_web_scanner_ignores_urls(tmp_path: pathlib.Path):
    sample = tmp_path / "demo_html.py"
    sample.write_text(
        'HTML = """\n'
        '<a href="https://example.com">link</a>\n'
        "<!-- banner -->\n"
        "/* rule */\n"
        "// js note\n"
        '"""\n'
    )
    found = find_embedded_web_comments(sample)
    assert [ln for ln, _ in found] == [3, 4, 5]


def test_ratchet_blocks_new_comments_and_tightens_on_removal(tmp_path: pathlib.Path):
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    target = src_dir / "mod.py"
    ratchet = tmp_path / ".comment-ratchet.json"

    target.write_text("a = 1  # one\nb = 2  # two\n")
    ratchet.write_text(json.dumps({"src/mod.py": 2}))
    assert check_ratchet(tmp_path, ratchet) == 0

    target.write_text("a = 1  # one\nb = 2  # two\nc = 3  # three\n")
    assert check_ratchet(tmp_path, ratchet) == 1
    assert check_ratchet(tmp_path, ratchet, update_ratchet=True) == 1
    assert json.loads(ratchet.read_text()) == {"src/mod.py": 2}

    target.write_text("a = 1  # one\nb = 2\n")
    assert check_ratchet(tmp_path, ratchet) == 1
    assert check_ratchet(tmp_path, ratchet, update_ratchet=True) == 0
    assert json.loads(ratchet.read_text()) == {"src/mod.py": 1}

    target.write_text("a = 1\nb = 2\n")
    assert check_ratchet(tmp_path, ratchet, update_ratchet=True) == 0
    assert json.loads(ratchet.read_text()) == {}
    assert check_ratchet(tmp_path, ratchet) == 0
