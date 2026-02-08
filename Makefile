.PHONY: install dev lint format test coverage docs clean

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

lint:
	ruff check src/ tests/
	mypy src/

format:
	ruff format src/ tests/
	ruff check --fix src/ tests/

test:
	pytest

coverage:
	pytest --cov-report=html
	open htmlcov/index.html

docs:
	cd docs && mkdocs serve

docs-build:
	cd docs && mkdocs build

clean:
	rm -rf dist/ build/ *.egg-info .mypy_cache .ruff_cache .pytest_cache htmlcov coverage.xml site/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
