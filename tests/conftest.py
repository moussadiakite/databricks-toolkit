"""Shared fixtures for the test suite."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from databricks_toolkit.client.auth import TokenAuth
from databricks_toolkit.client.databricks_client import (
    ClusterInfo,
    DatabricksClient,
    JobInfo,
    RunInfo,
)


@pytest.fixture()
def mock_client() -> MagicMock:
    """Return a mocked ``DatabricksClient`` with sensible defaults."""
    client = MagicMock(spec=DatabricksClient)

    client.list_jobs.return_value = [
        JobInfo(job_id=1, name="etl-daily", schedule="0 0 * * *", last_run_status="SUCCEEDED"),
        JobInfo(job_id=2, name="ml-training", schedule=None, last_run_status="RUNNING"),
    ]

    client.run_job.return_value = 100

    client.get_run.return_value = RunInfo(
        run_id=100,
        job_id=1,
        state="TERMINATED",
        start_time="1700000000",
        end_time="1700003600",
    )

    client.get_run_output.return_value = "Job completed successfully."

    client.list_clusters.return_value = [
        ClusterInfo(
            cluster_id="abc-123",
            name="dev-cluster",
            state="RUNNING",
            num_workers=4,
            spark_version="14.3.x-scala2.12",
            creator="user@example.com",
        ),
        ClusterInfo(
            cluster_id="def-456",
            name="prod-cluster",
            state="TERMINATED",
            num_workers=8,
            spark_version="14.3.x-scala2.12",
        ),
    ]

    client.get_cluster.return_value = ClusterInfo(
        cluster_id="abc-123",
        name="dev-cluster",
        state="RUNNING",
        num_workers=4,
        spark_version="14.3.x-scala2.12",
        creator="user@example.com",
    )

    client.export_notebook.return_value = "# Databricks notebook source\nprint('hello')"

    return client


@pytest.fixture()
def token_auth() -> TokenAuth:
    """Return a simple ``TokenAuth`` for testing."""
    return TokenAuth(token="dapi-test-token")
