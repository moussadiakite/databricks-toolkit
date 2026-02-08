"""Rich console helpers for formatted CLI output."""

from __future__ import annotations

import json
from typing import Any, Sequence

import click
from rich.console import Console
from rich.table import Table

console = Console()

STATUS_COLORS: dict[str, str] = {
    "RUNNING": "green",
    "SUCCEEDED": "green",
    "TERMINATED": "dim",
    "PENDING": "yellow",
    "QUEUED": "yellow",
    "SKIPPED": "yellow",
    "FAILED": "red",
    "ERROR": "red",
    "INTERNAL_ERROR": "red",
    "TERMINATING": "yellow",
    "RESTARTING": "cyan",
    "RESIZING": "cyan",
}


def status_style(state: str) -> str:
    """Return a Rich markup string for a given state.

    Args:
        state: The lifecycle state string.

    Returns:
        Rich-styled string.
    """
    color = STATUS_COLORS.get(state.upper(), "white")
    return f"[{color}]{state}[/{color}]"


def print_table(
    title: str,
    columns: Sequence[str],
    rows: Sequence[Sequence[str]],
) -> None:
    """Render a Rich table to the console.

    Args:
        title: Table title.
        columns: Column headers.
        rows: Row data (each row is a sequence of strings).
    """
    table = Table(title=title, show_lines=False, pad_edge=True)
    for col in columns:
        table.add_column(col)
    for row in rows:
        table.add_row(*row)
    console.print(table)


def print_json(data: Any) -> None:
    """Print data as formatted JSON to stdout.

    Args:
        data: Serializable data.
    """
    click.echo(json.dumps(data, indent=2, default=str))


def info(message: str) -> None:
    """Print an info message.

    Args:
        message: Text to display.
    """
    console.print(f"[cyan]>[/cyan] {message}")


def success(message: str) -> None:
    """Print a success message.

    Args:
        message: Text to display.
    """
    console.print(f"[green]OK[/green] {message}")


def error(message: str) -> None:
    """Print an error message.

    Args:
        message: Text to display.
    """
    console.print(f"[red]ERROR[/red] {message}")
