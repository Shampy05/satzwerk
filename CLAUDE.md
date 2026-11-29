@AGENTS.md

## Claude Code notes

- `AGENTS.md` is the single source of truth for project rules. Put new conventions there, not here, so every agent sees them.
- Use `uv run …` for Python tooling (pytest, pyright, ruff, alembic) so the project virtualenv is used.
- `.env` holds live API keys. Read settings from `src/config.py`, and never print `.env` values.
