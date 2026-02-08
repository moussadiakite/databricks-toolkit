# Jobs

Manage Databricks jobs from the command line.

## `dbtk jobs list`

List all jobs in the workspace.

```bash
dbtk jobs list
dbtk jobs list --limit 50
dbtk jobs list --json
```

| Option | Description |
|--------|-------------|
| `--limit` | Max number of jobs (default: 25) |
| `--json` | Output as JSON |

## `dbtk jobs run <job-id>`

Trigger a job run with real-time status tracking.

```bash
dbtk jobs run 123
dbtk jobs run 123 --no-wait
```

| Option | Description |
|--------|-------------|
| `--wait / --no-wait` | Wait for completion (default: wait) |

## `dbtk jobs status <run-id>`

Get the current status of a run.

```bash
dbtk jobs status 456
dbtk jobs status 456 --json
```

## `dbtk jobs logs <run-id>`

Display output logs from a completed run.

```bash
dbtk jobs logs 456
```

## `dbtk jobs cancel <run-id>`

Cancel a running job.

```bash
dbtk jobs cancel 456
```
