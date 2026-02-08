# Getting Started

## Installation

```bash
pip install databricks-toolkit
```

## Configuration

### Option 1: Environment Variables (recommended)

```bash
export DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
export DATABRICKS_TOKEN=dapi0123456789abcdef
```

### Option 2: Config File

Create `~/.databricks-toolkit.yml`:

```yaml
host: https://adb-123456.azuredatabricks.net
auth:
  token: dapi0123456789abcdef
log_level: INFO
```

### Option 3: CLI Flags

```bash
dbtk --host https://adb-123456.azuredatabricks.net jobs list
```

## Authentication Methods

| Method | Environment Variables |
|--------|----------------------|
| Personal Access Token | `DATABRICKS_TOKEN` |
| OAuth M2M | `DATABRICKS_CLIENT_ID` + `DATABRICKS_CLIENT_SECRET` |
| Azure AD | `AZURE_DATABRICKS_TOKEN` |
| AWS Profile | `AWS_PROFILE` + `DATABRICKS_TOKEN` |

The toolkit auto-detects the method based on which variables are set.

## First Commands

```bash
# List jobs
dbtk jobs list

# List clusters
dbtk clusters list

# Scaffold a new dbt project
dbtk init dbt my-analytics
```
