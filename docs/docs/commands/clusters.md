# Clusters

Manage Databricks clusters from the command line.

## `dbtk clusters list`

List all clusters in the workspace.

```bash
dbtk clusters list
dbtk clusters list --json
```

## `dbtk clusters start <cluster-id>`

Start a terminated cluster and optionally wait for it to reach RUNNING state.

```bash
dbtk clusters start abc-123
dbtk clusters start abc-123 --no-wait
```

| Option | Description |
|--------|-------------|
| `--wait / --no-wait` | Wait for RUNNING state (default: wait) |

## `dbtk clusters stop <cluster-id>`

Stop a running cluster.

```bash
dbtk clusters stop abc-123
```

## `dbtk clusters resize <cluster-id> <num-workers>`

Resize a cluster to a new worker count.

```bash
dbtk clusters resize abc-123 8
```

## `dbtk clusters info <cluster-id>`

Show detailed information about a cluster.

```bash
dbtk clusters info abc-123
dbtk clusters info abc-123 --json
```
