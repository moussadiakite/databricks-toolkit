"""Input validators for CLI arguments."""

from __future__ import annotations

import re

import click


def validate_job_id(ctx: click.Context, param: click.Parameter, value: int) -> int:
    """Validate that a job ID is a positive integer.

    Args:
        ctx: Click context.
        param: Click parameter.
        value: The raw value.

    Returns:
        Validated job ID.

    Raises:
        click.BadParameter: If the value is not positive.
    """
    if value <= 0:
        raise click.BadParameter("Job ID must be a positive integer.")
    return value


def validate_cluster_id(ctx: click.Context, param: click.Parameter, value: str) -> str:
    """Validate that a cluster ID looks well-formed.

    Args:
        ctx: Click context.
        param: Click parameter.
        value: The raw value.

    Returns:
        Validated cluster ID.

    Raises:
        click.BadParameter: If the value is empty or obviously malformed.
    """
    if not value or not value.strip():
        raise click.BadParameter("Cluster ID must not be empty.")
    return value.strip()


def validate_workspace_path(ctx: click.Context, param: click.Parameter, value: str) -> str:
    """Validate a Databricks workspace path.

    Args:
        ctx: Click context.
        param: Click parameter.
        value: The raw value.

    Returns:
        Validated path.

    Raises:
        click.BadParameter: If the path does not start with ``/``.
    """
    if not value.startswith("/"):
        raise click.BadParameter("Workspace path must start with '/'.")
    return value


def validate_project_name(name: str) -> str:
    """Validate a project name for scaffolding.

    Args:
        name: Proposed project name.

    Returns:
        Validated name.

    Raises:
        click.BadParameter: If the name contains invalid characters.
    """
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9_-]*$", name):
        raise click.BadParameter(
            "Project name must start with a letter and contain only "
            "letters, digits, hyphens, or underscores."
        )
    return name
