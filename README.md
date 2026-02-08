<!-- topics: databricks, cli, data-engineering, python, dbt, spark, etl, devtools -->
<!-- description: CLI toolkit to simplify daily Databricks workflows for data engineers — manage jobs, clusters, notebooks, and scaffold dbt/pipeline projects. -->

<h1 align="center">databricks-toolkit</h1>

<p align="center">
  <strong>A CLI toolkit to simplify daily Databricks workflows for data engineers.</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/databricks-toolkit/"><img src="https://img.shields.io/pypi/v/databricks-toolkit?style=flat-square" alt="PyPI version"></a>
  <a href="https://github.com/moussadiakite/databricks-toolkit/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/moussadiakite/databricks-toolkit/ci.yml?style=flat-square&label=CI" alt="CI"></a>
  <a href="https://codecov.io/gh/moussadiakite/databricks-toolkit"><img src="https://img.shields.io/codecov/c/github/moussadiakite/databricks-toolkit?style=flat-square" alt="Coverage"></a>
  <a href="https://pypi.org/project/databricks-toolkit/"><img src="https://img.shields.io/pypi/pyversions/databricks-toolkit?style=flat-square" alt="Python 3.10+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="License MIT"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/badge/code%20style-ruff-000000?style=flat-square" alt="Ruff"></a>
</p>

---

Born from a real mission where I built an internal CLI adopted by the entire data team (engineers, scientists, analysts), **databricks-toolkit** (`dbtk`) wraps the Databricks REST API with ergonomic commands and rich terminal output.

```
$ dbtk jobs list

                           Jobs
┌──────┬───────────────┬─────────────┬────────────┐
│ ID   │ Name          │ Schedule    │ Last Status│
├──────┼───────────────┼─────────────┼────────────┤
│ 101  │ etl-daily     │ 0 6 * * *   │ SUCCEEDED  │
│ 102  │ ml-training   │ 0 0 * * 0   │ RUNNING    │
│ 103  │ dbt-run       │ 0 8 * * 1-5 │ SUCCEEDED  │
│ 104  │ data-quality  │ —           │ FAILED     │
└──────┴───────────────┴─────────────┴────────────┘

$ dbtk clusters list

                          Clusters
┌──────────┬──────────────┬─────────┬─────────┬──────────────┐
│ ID       │ Name         │ State   │ Workers │ DBR Version  │
├──────────┼──────────────┼─────────┼─────────┼──────────────┤
│ abc-123  │ dev-cluster  │ RUNNING │ 4       │ 14.3.x       │
│ def-456  │ prod-cluster │ STOPPED │ 8       │ 14.3.x       │
└──────────┴──────────────┴─────────┴─────────┴──────────────┘
```

## Installation

```bash
pip install databricks-toolkit
```

## Quick Start

### 1. Configure

```bash
export DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
export DATABRICKS_TOKEN=dapi0123456789abcdef
```

Or create `~/.databricks-toolkit.yml`:

```yaml
host: https://adb-123456.azuredatabricks.net
auth:
  token: dapi0123456789abcdef
```

### 2. Use

```bash
dbtk jobs list                      # List all jobs
dbtk jobs run 101                   # Run a job and wait for completion
dbtk jobs run 101 --no-wait         # Fire and forget
dbtk jobs logs 5678                 # View run output

dbtk clusters list                  # List clusters
dbtk clusters start abc-123         # Start and wait for RUNNING
dbtk clusters resize abc-123 8      # Scale workers

dbtk notebooks export /Repos/team/notebook -o notebook.py
dbtk notebooks diff /Repos/team/notebook ./notebook.py

dbtk init dbt my-analytics          # Scaffold a dbt project
dbtk init pipeline my-etl           # Scaffold a Python pipeline
```

## Commands

### Jobs

| Command | Description |
|---------|-------------|
| `dbtk jobs list` | List jobs with schedule and last run status |
| `dbtk jobs run <job-id>` | Trigger a run with real-time tracking |
| `dbtk jobs status <run-id>` | Check run status |
| `dbtk jobs logs <run-id>` | View run output |
| `dbtk jobs cancel <run-id>` | Cancel a running job |

### Clusters

| Command | Description |
|---------|-------------|
| `dbtk clusters list` | List all clusters |
| `dbtk clusters start <id>` | Start a cluster (waits for RUNNING) |
| `dbtk clusters stop <id>` | Stop a cluster |
| `dbtk clusters resize <id> <n>` | Resize to n workers |
| `dbtk clusters info <id>` | Show cluster details |

### Notebooks

| Command | Description |
|---------|-------------|
| `dbtk notebooks export <path>` | Export a notebook locally |
| `dbtk notebooks import <local> <remote>` | Upload a notebook |
| `dbtk notebooks diff <remote> <local>` | Diff workspace vs local |

### Project Scaffolding

| Command | Description |
|---------|-------------|
| `dbtk init dbt <name>` | Scaffold a dbt project for Databricks |
| `dbtk init pipeline <name>` | Scaffold a Python pipeline project |

## Authentication

The toolkit auto-detects your auth method:

| Method | Environment Variables |
|--------|----------------------|
| Personal Access Token | `DATABRICKS_TOKEN` |
| OAuth M2M | `DATABRICKS_CLIENT_ID` + `DATABRICKS_CLIENT_SECRET` |
| Azure AD | `AZURE_DATABRICKS_TOKEN` |
| AWS Profile | `AWS_PROFILE` + `DATABRICKS_TOKEN` |

## JSON Output

All list and status commands support `--json` for scripting:

```bash
dbtk jobs list --json | jq '.[].name'
dbtk clusters info abc-123 --json
```

## Development

```bash
git clone https://github.com/moussadiakite/databricks-toolkit.git
cd databricks-toolkit
make dev       # Install with dev deps
make test      # Run tests
make lint      # Ruff + mypy
```

## License

MIT — see [LICENSE](LICENSE).

## Contact

<p>
  <a href="https://www.linkedin.com/in/moussadiakite1304/"><img src="https://img.shields.io/badge/LinkedIn-Moussa_Diakite-blue?style=flat-square&logo=linkedin" alt="LinkedIn"></a>
  <a href="mailto:moussa.diakite1304@gmail.com"><img src="https://img.shields.io/badge/Email-moussa.diakite1304%40gmail.com-red?style=flat-square&logo=gmail" alt="Email"></a>
</p>
