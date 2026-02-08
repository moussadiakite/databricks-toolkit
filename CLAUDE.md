# CLAUDE.md — databricks-toolkit

## Project Overview

A CLI toolkit (`dbtk`) for Databricks data engineers. Wraps the Databricks REST API with ergonomic Click commands and Rich output.

## Build & Test

```bash
make dev          # Install with dev deps
make test         # Run pytest with coverage
make lint         # Ruff + mypy strict
make format       # Auto-format
```

## Architecture

- `src/databricks_toolkit/cli/` — Click command groups (jobs, clusters, notebooks, init)
- `src/databricks_toolkit/client/` — Auth providers + HTTP client with retry
- `src/databricks_toolkit/config/` — YAML settings loader
- `src/databricks_toolkit/utils/` — Rich console helpers, validators
- `tests/` — All tests mock the HTTP layer, no real Databricks calls

## Conventions

- Python 3.10+, strict mypy, ruff linting
- Google-style docstrings
- All CLI commands support `--json` for machine-readable output
- Auth is resolved automatically: env vars > config file > error
