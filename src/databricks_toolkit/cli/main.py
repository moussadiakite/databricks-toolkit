"""Main CLI entrypoint for databricks-toolkit (``dbtk``)."""

from __future__ import annotations

import logging
import sys

import click

from databricks_toolkit import __version__
from databricks_toolkit.cli.clusters import clusters
from databricks_toolkit.cli.init_project import init
from databricks_toolkit.cli.jobs import jobs
from databricks_toolkit.cli.notebooks import notebooks
from databricks_toolkit.client.auth import AuthError, resolve_auth
from databricks_toolkit.client.databricks_client import DatabricksClient
from databricks_toolkit.config.settings import load_settings


@click.group()
@click.version_option(version=__version__, prog_name="dbtk")
@click.option("--host", envvar="DATABRICKS_HOST", help="Databricks workspace URL.")
@click.option(
    "--config",
    "config_path",
    type=click.Path(),
    default=None,
    help="Path to config file (default: ~/.databricks-toolkit.yml).",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False),
    default=None,
    help="Set logging verbosity.",
)
@click.pass_context
def app(ctx: click.Context, host: str | None, config_path: str | None, log_level: str | None) -> None:
    """Databricks Toolkit — CLI for data engineers.

    Manage jobs, clusters, notebooks, and scaffold new data projects.
    """
    from pathlib import Path

    ctx.ensure_object(dict)

    settings = load_settings(Path(config_path) if config_path else None)
    resolved_host = host or settings.host

    level = log_level or settings.log_level
    logging.basicConfig(level=getattr(logging, level.upper(), logging.WARNING))

    ctx.obj["settings"] = settings
    ctx.obj["host"] = resolved_host

    if ctx.invoked_subcommand == "init":
        return

    if not resolved_host:
        click.echo("Error: Databricks host is required. Set DATABRICKS_HOST or use --host.", err=True)
        sys.exit(1)

    try:
        auth = resolve_auth(settings)
    except AuthError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    ctx.obj["client"] = DatabricksClient(host=resolved_host, auth=auth)


app.add_command(jobs)
app.add_command(clusters)
app.add_command(notebooks)
app.add_command(init)


if __name__ == "__main__":
    app()
