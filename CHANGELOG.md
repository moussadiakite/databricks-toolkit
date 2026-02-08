# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-15

### Added

- CLI entrypoint `dbtk` with Click command groups.
- `dbtk jobs list|run|status|logs|cancel` commands.
- `dbtk clusters list|start|stop|resize|info` commands.
- `dbtk notebooks export|import|diff` commands.
- `dbtk init dbt|pipeline` project scaffolding.
- Multi-method authentication (PAT, OAuth M2M, Azure AD, AWS Profile).
- Databricks REST API client with retry and backoff.
- Rich console output with tables, spinners, and status colors.
- `--json` flag for machine-readable output on all list commands.
- Configuration via `~/.databricks-toolkit.yml`.
- Full test suite with 25+ tests.
- CI/CD with GitHub Actions (lint, test, release, docs).
- MkDocs documentation site.
