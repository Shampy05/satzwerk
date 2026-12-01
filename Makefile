.DEFAUL_GOAL := help
MAILPIT_NAME := mailpit-scratch

.PHONY: help sync lock add add-dev lint format format-check typecheck test coverage check clean build run mail-start css css-check stamp

help: ## show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-14s\033[0m %s\n", $$1, $$2}'

# ---- Setup ----

sync: ## Install/sync all deps (incl. dev) from uv.lock, creating .venv if needed
	uv sync --all-extras --dev

lock: ## Re-resolve dependencies and update uv.lock
	uv lock

add: ## Add a runtime dependency: make add pkg=requests
	uv add ${pkg}

add-dev: ## Add a dev dependency: make add-dev pkg=requests
	uv add --dev ${pkg}

# ---- Analyzer ----

stamp: ## Re-stamp ANALYZER_VERSION after a prompt, model or count_words change (see scripts/stamp_analyzer.py)
	uv run python -m scripts.stamp_analyzer

# ---- Frontend ----

css: ## Compile src/ai/demo.css with the pinned Tailwind CLI (run after editing demo_html.py)
	uv run python scripts/build_demo_css.py

css-check: ## Fail if src/ai/demo.css is stale
	uv run python scripts/build_demo_css.py --check

# ---- Code quality ----

lint: ## Check code style, lint errors, and comment ban ratchet
	uv run ruff check .
	uv run python scripts/lint_no_comments.py

format: ## Auto-format and auto-fix with ruff
	uv run ruff format .
	uv run ruff check --fix .

format-check: ## Check formatting without modifying files (for CI)
	uv run ruff format --check .

typecheck: ## Run pyright
	uv run pyright

# ---- Housekeeping ----

clean: ## Remove caches and build artifacts (keeps .venv)
	rm -rf build dist *.egg-info
	rm -rf .pytest-cache .ruff_cache .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +

# ---- Development server ----

dev: ## Run the FastAPI server in development mode with hot-reloading
	uv run uvicorn src.main:app --env-file .env --reload --port 8000

# ---- Infrastructure ----

up: ## Start the local PostgreSQL and Valkey containers in the background
	docker compose up -d

down: ## Stop and remove the local containers
	docker compose down

# ---- Database migrations ----

migrate: ## Generate a new Alembic migration (usage: make migrate m="added chunk table")
	uv run alembic revision --autogenerate -m "$(m)"

upgrade: ## Apply all pending database migrations to the database
	uv run alembic upgrade head

# ---- Mailpit ----

mail-start: ## Start the mailpit container at port 1025
	@docker run --rm -d \
		--name $(MAILPIT_NAME) \
		-p 1025:1025 \
		-p 8025:8025 \
		axllent/mailpit
	@echo "Mailput running: SMTP on port 1025, Web UI at http://localhost:8025"

mail-stop: ## Stop the mailpit container
	@docker stop {MAILPIT_NAME} 2>/dev/null || null
	@echo "Mailpit stopped"

# ---- Testing ----

test: ## Run the pytest suite
	uv run pytest

coverage: ## Report test coverage of src/ (a report, not a gate)
	uv run pytest --cov --cov-report=term-missing:skip-covered
