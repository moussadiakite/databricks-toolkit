# Configuration

## Config File

Create `~/.databricks-toolkit.yml` to set defaults:

```yaml
# Databricks workspace URL
host: https://adb-123456.azuredatabricks.net

# Authentication (see below for options)
auth:
  token: dapi0123456789abcdef

# Default cluster for operations
default_cluster_id: abc-123-def

# Logging verbosity: DEBUG, INFO, WARNING, ERROR
log_level: WARNING
```

## Authentication Options

### Personal Access Token

```yaml
auth:
  token: dapi0123456789abcdef
```

Or via environment:

```bash
export DATABRICKS_TOKEN=dapi0123456789abcdef
```

### OAuth M2M

```yaml
auth:
  client_id: your-client-id
  client_secret: your-client-secret
```

Or via environment:

```bash
export DATABRICKS_CLIENT_ID=your-client-id
export DATABRICKS_CLIENT_SECRET=your-client-secret
```

## Precedence

1. CLI flags (`--host`)
2. Environment variables (`DATABRICKS_HOST`)
3. Config file (`~/.databricks-toolkit.yml`)
