"""CLI commands for scaffolding new data projects."""

from __future__ import annotations

from pathlib import Path

import click
from jinja2 import Environment, FileSystemLoader

from databricks_toolkit.utils.console import error, info, success
from databricks_toolkit.utils.validators import validate_project_name

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def _render_template(template_dir: Path, output_dir: Path, context: dict[str, str]) -> None:
    """Render all ``.j2`` templates from a directory into the output directory.

    Args:
        template_dir: Source template directory.
        output_dir: Destination directory.
        context: Template variables.
    """
    env = Environment(loader=FileSystemLoader(str(template_dir)), keep_trailing_newline=True)

    for template_path in template_dir.rglob("*.j2"):
        relative = template_path.relative_to(template_dir)
        out_file = output_dir / str(relative).removesuffix(".j2")
        out_file.parent.mkdir(parents=True, exist_ok=True)

        template = env.get_template(str(relative))
        rendered = template.render(**context)
        out_file.write_text(rendered)
        info(f"  Created {out_file.relative_to(output_dir)}")


@click.group()
def init() -> None:
    """Scaffold a new data project."""


@init.command("dbt")
@click.argument("project_name")
@click.option("--catalog", default="main", help="Unity Catalog name.")
@click.option("--schema", default="default", help="Default schema.")
def init_dbt(project_name: str, catalog: str, schema: str) -> None:
    """Scaffold a dbt project configured for Databricks."""
    project_name = validate_project_name(project_name)
    output_dir = Path.cwd() / project_name

    if output_dir.exists():
        error(f"Directory '{project_name}' already exists.")
        raise SystemExit(1)

    info(f"Creating dbt project '{project_name}'...")
    template_dir = TEMPLATES_DIR / "dbt_project"

    context = {
        "project_name": project_name,
        "catalog": catalog,
        "schema": schema,
    }

    output_dir.mkdir(parents=True)
    _render_template(template_dir, output_dir, context)

    # Create non-template directories
    (output_dir / "models" / "staging").mkdir(parents=True, exist_ok=True)
    (output_dir / "models" / "marts").mkdir(parents=True, exist_ok=True)
    (output_dir / "tests").mkdir(exist_ok=True)
    (output_dir / "macros").mkdir(exist_ok=True)
    (output_dir / "seeds").mkdir(exist_ok=True)

    success(f"dbt project '{project_name}' created at ./{project_name}")


@init.command("pipeline")
@click.argument("project_name")
def init_pipeline(project_name: str) -> None:
    """Scaffold a Python pipeline project for Databricks."""
    project_name = validate_project_name(project_name)
    output_dir = Path.cwd() / project_name

    if output_dir.exists():
        error(f"Directory '{project_name}' already exists.")
        raise SystemExit(1)

    info(f"Creating pipeline project '{project_name}'...")
    template_dir = TEMPLATES_DIR / "pipeline_project"

    context = {
        "project_name": project_name,
        "module_name": project_name.replace("-", "_"),
    }

    output_dir.mkdir(parents=True)
    _render_template(template_dir, output_dir, context)

    # Create standard structure
    module_dir = output_dir / "src" / context["module_name"]
    module_dir.mkdir(parents=True, exist_ok=True)
    (module_dir / "__init__.py").write_text(f'"""Pipeline package: {project_name}."""\n')
    (output_dir / "tests").mkdir(exist_ok=True)
    (output_dir / "tests" / "__init__.py").touch()

    success(f"Pipeline project '{project_name}' created at ./{project_name}")
