"""CLI commands for managing Databricks clusters."""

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
from databricks_toolkit.utils.validators import validate_cluster_id


def _get_client(ctx: click.Context) -> DatabricksClient:
    return ctx.obj["client"]  # type: ignore[no-any-return]


@click.group()
def clusters() -> None:
    """Manage Databricks clusters."""


@clusters.command("list")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
@click.pass_context
def list_clusters(ctx: click.Context, as_json: bool) -> None:
    """List all clusters in the workspace."""
    client = _get_client(ctx)
    cluster_list = client.list_clusters()

    if as_json:
        print_json([asdict(c) for c in cluster_list])
        return

    rows = [
        (
            c.cluster_id,
            c.name,
            status_style(c.state),
            str(c.num_workers or "—"),
            c.spark_version or "—",
        )
        for c in cluster_list
    ]
    print_table("Clusters", ["ID", "Name", "State", "Workers", "DBR Version"], rows)


@clusters.command("start")
@click.argument("cluster_id", callback=validate_cluster_id)
@click.option("--wait/--no-wait", default=True, help="Wait until the cluster is RUNNING.")
@click.pass_context
def start_cluster(ctx: click.Context, cluster_id: str, wait: bool) -> None:
    """Start a terminated cluster."""
    client = _get_client(ctx)
    info(f"Starting cluster {cluster_id}...")
    client.start_cluster(cluster_id)

    if not wait:
        success("Start command sent.")
        return

    with console.status("[cyan]Waiting for cluster to start...") as _:
        while True:
            cluster = client.get_cluster(cluster_id)
            if cluster.state == "RUNNING":
                break
            if cluster.state in ("ERROR", "TERMINATED"):
                error(f"Cluster entered state: {cluster.state}")
                return
            time.sleep(10)

    success(f"Cluster {cluster_id} is now RUNNING.")


@clusters.command("stop")
@click.argument("cluster_id", callback=validate_cluster_id)
@click.pass_context
def stop_cluster(ctx: click.Context, cluster_id: str) -> None:
    """Stop a running cluster."""
    client = _get_client(ctx)
    info(f"Stopping cluster {cluster_id}...")
    try:
        client.stop_cluster(cluster_id)
        success(f"Cluster {cluster_id} stop initiated.")
    except Exception as exc:
        error(f"Failed to stop cluster: {exc}")


@clusters.command("resize")
@click.argument("cluster_id", callback=validate_cluster_id)
@click.argument("num_workers", type=int)
@click.pass_context
def resize_cluster(ctx: click.Context, cluster_id: str, num_workers: int) -> None:
    """Resize a cluster to a given number of workers."""
    client = _get_client(ctx)
    info(f"Resizing cluster {cluster_id} to {num_workers} workers...")
    try:
        client.resize_cluster(cluster_id, num_workers)
        success(f"Cluster {cluster_id} resized to {num_workers} workers.")
    except Exception as exc:
        error(f"Failed to resize cluster: {exc}")


@clusters.command("info")
@click.argument("cluster_id", callback=validate_cluster_id)
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
@click.pass_context
def cluster_info(ctx: click.Context, cluster_id: str, as_json: bool) -> None:
    """Show details of a cluster."""
    client = _get_client(ctx)
    cluster = client.get_cluster(cluster_id)

    if as_json:
        print_json(asdict(cluster))
        return

    rows = [
        ("Cluster ID", cluster.cluster_id),
        ("Name", cluster.name),
        ("State", status_style(cluster.state)),
        ("Workers", str(cluster.num_workers or "—")),
        ("DBR Version", cluster.spark_version or "—"),
        ("Creator", cluster.creator or "—"),
    ]
    print_table("Cluster Info", ["Field", "Value"], rows)
