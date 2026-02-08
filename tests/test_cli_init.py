"""Tests for the init CLI commands."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from databricks_toolkit.cli.main import app


class TestInitDbt:
    def test_scaffold_dbt_project(self, tmp_path: Path) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(
                app,
                ["init", "dbt", "my-project"],
                obj={"settings": None, "host": None},
            )
            assert result.exit_code == 0
            project_dir = Path("my-project")
            assert project_dir.exists()
            assert (project_dir / "dbt_project.yml").exists()
            assert (project_dir / "profiles.yml").exists()
            assert (project_dir / "models" / "staging").is_dir()
            assert (project_dir / "models" / "marts").is_dir()
            assert (project_dir / "tests").is_dir()
            assert (project_dir / "macros").is_dir()
            assert (project_dir / "seeds").is_dir()

    def test_scaffold_with_options(self, tmp_path: Path) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(
                app,
                ["init", "dbt", "analytics", "--catalog", "prod_catalog", "--schema", "analytics"],
                obj={"settings": None, "host": None},
            )
            assert result.exit_code == 0
            content = (Path("analytics") / "profiles.yml").read_text()
            assert "prod_catalog" in content

    def test_existing_dir_fails(self, tmp_path: Path) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem(temp_dir=tmp_path):
            Path("existing").mkdir()
            result = runner.invoke(
                app,
                ["init", "dbt", "existing"],
                obj={"settings": None, "host": None},
            )
            assert result.exit_code != 0

    def test_invalid_name_fails(self, tmp_path: Path) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(
                app,
                ["init", "dbt", "123-bad"],
                obj={"settings": None, "host": None},
            )
            assert result.exit_code != 0


class TestInitPipeline:
    def test_scaffold_pipeline(self, tmp_path: Path) -> None:
        runner = CliRunner()
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(
                app,
                ["init", "pipeline", "my-pipeline"],
                obj={"settings": None, "host": None},
            )
            assert result.exit_code == 0
            project_dir = Path("my-pipeline")
            assert project_dir.exists()
            assert (project_dir / "pyproject.toml").exists()
            assert (project_dir / "src" / "my_pipeline" / "__init__.py").exists()
            assert (project_dir / "tests").is_dir()
