# Contributing to databricks-toolkit

Thank you for your interest in contributing! This guide will help you get started.

## Development Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/moussadiakite/databricks-toolkit.git
   cd databricks-toolkit
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. **Install in development mode:**
   ```bash
   make dev
   ```

4. **Install pre-commit hooks:**
   ```bash
   pre-commit install
   ```

## Development Workflow

### Running Tests

```bash
make test
```

### Linting and Formatting

```bash
make lint      # Check for issues
make format    # Auto-fix issues
```

### Building Documentation

```bash
make docs      # Local dev server at http://127.0.0.1:8000
```

## Pull Request Process

1. Create a feature branch from `main`.
2. Write tests for new functionality.
3. Ensure all tests pass and linting is clean.
4. Update documentation if needed.
5. Submit a pull request using the PR template.

## Code Style

- Type hints on all public functions and methods.
- Google-style docstrings.
- Follow existing patterns in the codebase.
- Keep functions focused and small.

## Reporting Issues

Use the GitHub issue templates for bug reports and feature requests.
