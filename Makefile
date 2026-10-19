.PHONY: install run debug clean lint lint-strict

install:
	uv sync

run:
	uv run python main.py

debug:
	uv run python -m pdb main.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	uv run flake8 . --exclude=.venv
	uv run mypy . --exclude=.venv

lint-strict:
	uv run flake8 . --exclude=.venv
	uv run mypy . --strict --exclude=.venv