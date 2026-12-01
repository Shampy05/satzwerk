---
name: delete-comment
description: >-
  Audit, categorize, and remove code comments in Satzwerk using the four-category
  triage (Tautology, Stale, Excuse, Decision Record), update ADRs and issues, and
  tighten the comment-ban ratchet. Use when triggered as /delete-comment or when
  cleaning up comments in a file, PR, or the full repository.
---

# Delete Comment

Audit code comments in target files (or the whole repository), act on each comment by category, and tighten `.comment-ratchet.json`.

## Categories and Actions

Classify every non-directive comment into exactly one category and apply its action:

| Category | Definition | Action |
| :--- | :--- | :--- |
| **Tautology** | Repeats what is already visible from the code (section dividers, restating identifiers, test step labels). | Delete the comment. |
| **Stale** | References code, behaviour, or boilerplate that is no longer relevant (commented-out code, template placeholders). | Delete the comment. |
| **Excuse** | Justifies a hacky workaround, dead compatibility shim, or brittle private-attribute access instead of fixing the root cause. | Delete the comment and file a GitHub issue to fix the underlying hack (or produce a ready-to-file issue spec if `gh` is unavailable). |
| **Decision Record** | Documents an important, non-obvious architectural, security, privacy, or pedagogical decision. | Move the rationale into an existing or new ADR under `docs/adr/`, then delete the comment. |

Machine-read tool pragmas (`# noqa`, `# pyright: ignore[...]`, `# type: ignore`, `# pragma: no cover`, `# fmt:`, `# ruff:`, `#!`) are exempt from deletion, though hacky suppressions should still be tracked as **Excuse** issues.

## Workflow

1. **List comments** in the target scope (or check `.comment-ratchet.json` for files with remaining budget):
   ```bash
   uv run python scripts/lint_no_comments.py
   ```
   To inspect exact comment lines in a file, use Python's `tokenize` module (never regex on `#`, which hits strings).
2. **Categorize every comment** before editing. Check `docs/adr/` first so you append to an existing ADR when a decision fits, or create the next numbered `docs/adr/NNNN-*.md` file.
3. **Apply actions**:
   - Delete Tautology, Stale, Excuse, and migrated Decision Record comments.
   - File GitHub issues (via `gh issue create`, or provide copy-pasteable specs if `gh` is unavailable) for every Excuse comment.
   - Update or create ADRs in `docs/adr/` for every Decision Record comment.
4. **Tighten the ratchet**:
   ```bash
   uv run python scripts/lint_no_comments.py --update-ratchet
   ```
   This lowers per-file budgets in `.comment-ratchet.json` and removes files that reach `0`. It never raises budgets.
5. **Verify**:
   ```bash
   uv run ruff format --check .
   make lint
   uv run pyright src/
   uv run pytest
   ```
   All checks must pass with zero errors.
