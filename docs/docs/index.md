# databricks-toolkit

A CLI toolkit to simplify daily Databricks workflows for data engineers.

## Features

- **Jobs management** — list, run, monitor, and cancel Databricks jobs.
- **Clusters management** — start, stop, resize, and inspect clusters.
- **Notebooks** — export, import, and diff notebooks between workspace and local.
- **Project scaffolding** — bootstrap dbt and pipeline projects pre-configured for Databricks.
- **Rich output** — coloured tables, spinners, and `--json` for scripting.
- **Multi-auth** — PAT, OAuth M2M, Azure AD, AWS Profile with automatic detection.

## Quick Start

```bash
pip install databricks-toolkit
export DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
export DATABRICKS_TOKEN=dapi...

dbtk jobs list
dbtk clusters list
dbtk init dbt my-analytics
```

See [Getting Started](getting-started.md) for detailed setup instructions.
