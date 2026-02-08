"""CLI commands for managing Databricks jobs."""

from __future__ import annotations

import time
from dataclasses import asdict

import click

from databricks_toolkit.client.databricks_client import DatabricksClient
from databricks_toolkit.utils.console import (
    console,
    error,
    info,
    print_json,
    print_table,
    status_style,
    success,
)
from databricks_toolkit.utils.validators import validate_job_id


def _get_client(ctx: click.Context) -> DatabricksClient:
    return ctx.obj["client"]  # type: ignore[no-any-return]


@click.group()
def jobs() -> None:
    """Manage Databricks jobs."""


@jobs.command("list")
@click.option("--limit", default=25, help="Max number of jobs to display.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
@click.pass_context
def list_jobs(ctx: click.Context, limit: int, as_json: bool) -> None:
    """List jobs in the workspace."""
    client = _get_client(ctx)
    job_list = client.list_jobs(limit=limit)

    if as_json:
        print_json([asdict(j) for j in job_list])
        return

    rows = [
        (
            str(j.job_id),
            j.name,
            j.schedule or "—",
            status_style(j.last_run_status or "—"),
        )
        for j in job_list
    ]
    print_table("Jobs", ["ID", "Name", "Schedule", "Last Status"], rows)


@jobs.command("run")
@click.argument("job_id", type=int, callback=validate_job_id)
@click.option("--wait/--no-wait", default=True, help="Wait for completion.")
@click.pass_context
def run_job(ctx: click.Context, job_id: int, wait: bool) -> None:
    """Trigger a job run."""
    client = _get_client(ctx)
    info(f"Starting job {job_id}...")
    run_id = client.run_job(job_id)
    success(f"Run {run_id} triggered.")

    if not wait:
        return

    with console.status("[cyan]Waiting for run to complete...") as _:
        while True:
            run = client.get_run(run_id)
            if run.state in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):
                break
            time.sleep(5)

    run = client.get_run(run_id)
    console.print(f"Run {run_id} finished: {status_style(run.state)}")


@jobs.command("status")
@click.argument("run_id", type=int)
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
@click.pass_context
def run_status(ctx: click.Context, run_id: int, as_json: bool) -> None:
    """Get the status of a job run."""
    client = _get_client(ctx)
    run = client.get_run(run_id)

    if as_json:
        print_json(asdict(run))
        return

    info(f"Run {run.run_id}  job={run.job_id}  state={status_style(run.state)}")


@jobs.command("logs")
@click.argument("run_id", type=int)
@click.pass_context
def run_logs(ctx: click.Context, run_id: int) -> None:
    """Display logs for a job run."""
    client = _get_client(ctx)
    output = client.get_run_output(run_id)
    console.print(output)


@jobs.command("cancel")
@click.argument("run_id", type=int)
@click.pass_context
def cancel_run(ctx: click.Context, run_id: int) -> None:
    """Cancel a running job."""
    client = _get_client(ctx)
    try:
        client.cancel_run(run_id)
        success(f"Run {run_id} cancelled.")
    except Exception as exc:
        error(f"Failed to cancel run {run_id}: {exc}")
