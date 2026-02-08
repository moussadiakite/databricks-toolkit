"""Tests for the clusters CLI commands."""

from __future__ import annotations

from unittest.mock import MagicMock

from click.testing import CliRunner

from databricks_toolkit.cli.main import app


def _invoke(mock_client: MagicMock, args: list[str]) -> object:
    runner = CliRunner()
    return runner.invoke(app, args, obj={"client": mock_client, "settings": None, "host": "https://test.databricks.com"})


class TestClustersList:
    def test_list_table(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "list"])
        assert result.exit_code == 0
        assert "dev-cluster" in result.output
        assert "prod-cluster" in result.output

    def test_list_json(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "list", "--json"])
        assert result.exit_code == 0
        assert '"cluster_id"' in result.output


class TestClustersStart:
    def test_start_no_wait(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "start", "abc-123", "--no-wait"])
        assert result.exit_code == 0
        mock_client.start_cluster.assert_called_once_with("abc-123")


class TestClustersStop:
    def test_stop(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "stop", "abc-123"])
        assert result.exit_code == 0
        mock_client.stop_cluster.assert_called_once_with("abc-123")


class TestClustersResize:
    def test_resize(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "resize", "abc-123", "8"])
        assert result.exit_code == 0
        mock_client.resize_cluster.assert_called_once_with("abc-123", 8)


class TestClustersInfo:
    def test_info_table(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "info", "abc-123"])
        assert result.exit_code == 0
        assert "dev-cluster" in result.output

    def test_info_json(self, mock_client: MagicMock) -> None:
        result = _invoke(mock_client, ["clusters", "info", "abc-123", "--json"])
        assert result.exit_code == 0
        assert '"abc-123"' in result.output
