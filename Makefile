PORT ?= 8501

.PHONY: setup db-init db-check dev test check

setup:
	uv sync --locked
	git config core.hooksPath .githooks

db-init:
	uv run python -m database.create_tables

db-check:
	uv run python -m database.check

dev:
	uv run streamlit run app.py --server.port $(PORT) --server.address 127.0.0.1

test:
	uv run pytest

check:
	uv run ruff check .
	uv run pytest
