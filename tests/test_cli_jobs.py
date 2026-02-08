"""Tests for the jobs CLI commands."""

from __future__ import annotations

from unittest.mock import MagicMock

from click.testing import CliRunner

from databricks_toolkit.cli.main import app
from databricks_toolkit.client.databricks_client import JobInfo, RunInfo


def _invoke(mock_client: MagicMock, args: list[str]) -> object:
    """Invoke the CLI with a mocked client."""
    runner = CliRunner()
    return runner.invoke(app, args, obj={"client": mock_client, "settings": None, "host": "https://test.databricks.com"})


class TestJobsList:
    def test_list_table(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "list"])
        assert result.exit_code == 0
        assert "etl-daily" in result.output
        assert "ml-training" in result.output

    def test_list_json(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "list", "--json"])
        assert result.exit_code == 0
        assert '"job_id": 1' in result.output

    def test_list_with_limit(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "list", "--limit", "10"])
        assert result.exit_code == 0
        mock_client.list_jobs.assert_called_with(limit=10)


class TestJobsRun:
    def test_run_no_wait(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "run", "1", "--no-wait"])
        assert result.exit_code == 0
        assert "100" in result.output
        mock_client.run_job.assert_called_once_with(1)

    def test_run_invalid_id(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "run", "0"])
        assert result.exit_code != 0


class TestJobsStatus:
    def test_status_table(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "status", "100"])
        assert result.exit_code == 0
        assert "100" in result.output

    def test_status_json(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "status", "100", "--json"])
        assert result.exit_code == 0
        assert '"run_id": 100' in result.output


class TestJobsLogs:
    def test_logs(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "logs", "100"])
        assert result.exit_code == 0
        assert "Job completed successfully" in result.output


class TestJobsCancel:
    def test_cancel(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["jobs", "cancel", "100"])
        assert result.exit_code == 0
        mock_client.cancel_run.assert_called_once_with(100)
