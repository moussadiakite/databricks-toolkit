"""CLI commands for managing Databricks notebooks."""

from __future__ import annotations

import base64
import difflib
from pathlib import Path

import click

from databricks_toolkit.client.databricks_client import DatabricksClient
from databricks_toolkit.utils.console import console, error, info, success
from databricks_toolkit.utils.validators import validate_workspace_path


def _get_client(ctx: click.Context) -> DatabricksClient:
    return ctx.obj["client"]  # type: ignore[no-any-return]


@click.group()
def notebooks() -> None:
    """Manage Databricks notebooks."""


@notebooks.command("export")
@click.argument("path", callback=validate_workspace_path)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["SOURCE", "HTML", "JUPYTER", "DBC"], case_sensitive=False),
    default="SOURCE",
    help="Export format.",
)
@click.option("--output", "-o", type=click.Path(), default=None, help="Local output file path.")
@click.pass_context
def export_notebook(ctx: click.Context, path: str, fmt: str, output: str | None) -> None:
    """Export a notebook from the workspace."""
    client = _get_client(ctx)
    info(f"Exporting {path} as {fmt}...")

    content = client.export_notebook(path, fmt=fmt.upper())

    if output:
        out_path = Path(output)
        out_path.write_text(content)
        success(f"Saved to {out_path}")
    else:
        console.print(content)


@notebooks.command("import")
@click.argument("local_path", type=click.Path(exists=True))
@click.argument("workspace_path", callback=validate_workspace_path)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["SOURCE", "HTML", "JUPYTER", "DBC"], case_sensitive=False),
    default="SOURCE",
    help="Import format.",
)
@click.option(
    "--language",
    type=click.Choice(["PYTHON", "SCALA", "SQL", "R"], case_sensitive=False),
    default="PYTHON",
    help="Notebook language.",
)
@click.pass_context
def import_notebook(
    ctx: click.Context,
    local_path: str,
    workspace_path: str,
    fmt: str,
    language: str,
) -> None:
    """Import a local file as a notebook into the workspace."""
    client = _get_client(ctx)
    content_bytes = Path(local_path).read_bytes()
    encoded = base64.b64encode(content_bytes).decode("utf-8")

    info(f"Importing {local_path} -> {workspace_path}...")
    client.import_notebook(workspace_path, encoded, fmt=fmt.upper(), language=language.upper())
    success(f"Imported to {workspace_path}")


@notebooks.command("diff")
@click.argument("workspace_path", callback=validate_workspace_path)
@click.argument("local_path", type=click.Path(exists=True))
@click.pass_context
def diff_notebook(ctx: click.Context, workspace_path: str, local_path: str) -> None:
    """Show diff between a workspace notebook and a local file."""
    client = _get_client(ctx)
    info(f"Comparing {workspace_path} with {local_path}...")

    remote_content = client.export_notebook(workspace_path, fmt="SOURCE")
    local_content = Path(local_path).read_text()

    remote_lines = remote_content.splitlines(keepends=True)
    local_lines = local_content.splitlines(keepends=True)

    diff = difflib.unified_diff(
        remote_lines,
        local_lines,
        fromfile=f"workspace:{workspace_path}",
        tofile=local_path,
    )
    diff_text = "".join(diff)

    if diff_text:
        console.print(diff_text)
    else:
        success("Files are identical.")
