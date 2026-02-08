"""Tests for the DatabricksClient HTTP wrapper."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import httpx
import pytest

from databricks_toolkit.client.auth import TokenAuth
from databricks_toolkit.client.databricks_client import (
    DatabricksClient,
    DatabricksClientError,
)
from databricks_toolkit.client.retry import RetryConfig


def _make_client(mock_httpx: MagicMock) -> DatabricksClient:
    """Create a client with a mocked httpx.Client."""
    auth = TokenAuth(token="test-token")
    client = DatabricksClient(
        host="https://test.databricks.com",
        auth=auth,
        retry_config=RetryConfig(max_retries=1, base_delay=0.0),
    )
    client._http = mock_httpx
    return client


class TestListJobs:
    def test_returns_jobs(self) -> None:
        mock_http = MagicMock()
        response = MagicMock()
        response.is_success = True
        response.json.return_value = {
            "jobs": [
                {
                    "job_id": 1,
                    "settings": {"name": "etl", "schedule": {"quartz_cron_expression": "0 0 * * *"}},
                },
                {
                    "job_id": 2,
                    "settings": {"name": "ml"},
                },
            ]
        }
        mock_http.request.return_value = response

        client = _make_client(mock_http)
        jobs = client.list_jobs()

        assert len(jobs) == 2
        assert jobs[0].job_id == 1
        assert jobs[0].name == "etl"
        assert jobs[0].schedule == "0 0 * * *"
        assert jobs[1].schedule is None

    def test_empty_response(self) -> None:
        mock_http = MagicMock()
        response = MagicMock()
        response.is_success = True
        response.json.return_value = {}
        mock_http.request.return_value = response

        client = _make_client(mock_http)
        assert client.list_jobs() == []


class TestRunJob:
    def test_returns_run_id(self) -> None:
        mock_http = MagicMock()
        response = MagicMock()
        response.is_success = True
        response.json.return_value = {"run_id": 42}
        mock_http.request.return_value = response

        client = _make_client(mock_http)
        assert client.run_job(1) == 42


class TestGetRun:
    def test_returns_run_info(self) -> None:
        mock_http = MagicMock()
        response = MagicMock()
        response.is_success = True
        response.json.return_value = {
            "run_id": 42,
            "job_id": 1,
            "state": {"life_cycle_state": "TERMINATED"},
            "start_time": 1700000000,
        }
        mock_http.request.return_value = response

        client = _make_client(mock_http)
        run = client.get_run(42)

        assert run.run_id == 42
        assert run.state == "TERMINATED"


class TestListClusters:
    def test_returns_clusters(self) -> None:
        mock_http = MagicMock()
        response = MagicMock()
        response.is_success = True
        response.json.return_value = {
            "clusters": [
                {
                    "cluster_id": "abc",
                    "cluster_name": "dev",
                    "state": "RUNNING",
                    "num_workers": 2,
                    "spark_version": "14.3.x",
                },
            ]
        }
        mock_http.request.return_value = response

        client = _make_client(mock_http)
        clusters = client.list_clusters()

        assert len(clusters) == 1
        assert clusters[0].cluster_id == "abc"
        assert clusters[0].state == "RUNNING"


class TestErrorHandling:
    def test_non_retryable_error_raises(self) -> None:
        mock_http = MagicMock()
        response = MagicMock()
        response.is_success = False
        response.status_code = 404
        response.text = "Not Found"
        mock_http.request.return_value = response

        client = _make_client(mock_http)
        with pytest.raises(DatabricksClientError, match="404"):
            client.list_jobs()

    @patch("databricks_toolkit.client.retry.time.sleep")
    def test_retryable_error_retries(self, mock_sleep: MagicMock) -> None:
        mock_http = MagicMock()

        fail_response = MagicMock()
        fail_response.is_success = False
        fail_response.status_code = 429
        fail_response.text = "Rate limited"

        ok_response = MagicMock()
        ok_response.is_success = True
        ok_response.json.return_value = {"jobs": []}

        mock_http.request.side_effect = [fail_response, ok_response]

        client = _make_client(mock_http)
        result = client.list_jobs()

        assert result == []
        assert mock_http.request.call_count == 2
