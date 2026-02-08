"""Typed wrapper around the Databricks REST API."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any

import httpx

from databricks_toolkit.client.auth import AuthProvider
from databricks_toolkit.client.retry import RetryConfig, should_retry, wait_with_backoff

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Response dataclasses
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class JobInfo:
    """Minimal representation of a Databricks job."""

    job_id: int
    name: str
    schedule: str | None = None
    last_run_status: str | None = None
    last_run_time: str | None = None


@dataclass(frozen=True)
class RunInfo:
    """Minimal representation of a Databricks job run."""

    run_id: int
    job_id: int
    state: str
    start_time: str | None = None
    end_time: str | None = None


@dataclass(frozen=True)
class ClusterInfo:
    """Minimal representation of a Databricks cluster."""

    cluster_id: str
    name: str
    state: str
    num_workers: int | None = None
    spark_version: str | None = None
    creator: str | None = None


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class DatabricksClientError(Exception):
    """Raised on non-retryable API errors."""


class DatabricksClient:
    """High-level client for the Databricks REST API.

    Args:
        host: Databricks workspace URL (e.g. ``https://adb-123.azuredatabricks.net``).
        auth: An ``AuthProvider`` instance.
        retry_config: Optional retry configuration.
    """

    def __init__(
        self,
        host: str,
        auth: AuthProvider,
        retry_config: RetryConfig | None = None,
    ) -> None:
        self._host = host.rstrip("/")
        self._auth = auth
        self._retry = retry_config or RetryConfig()
        self._http = httpx.Client(
            base_url=self._host,
            headers=self._auth.get_headers(),
            timeout=30.0,
        )

    # -- internal helpers ---------------------------------------------------

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """Execute an HTTP request with retry logic.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            **kwargs: Forwarded to ``httpx.Client.request``.

        Returns:
            Parsed JSON response body.

        Raises:
            DatabricksClientError: On a non-retryable or exhausted-retry error.
        """
        for attempt in range(self._retry.max_retries + 1):
            logger.debug("%s %s%s", method, self._host, path)
            response = self._http.request(method, path, **kwargs)

            if response.is_success:
                return response.json()  # type: ignore[no-any-return]

            if should_retry(response, self._retry) and attempt < self._retry.max_retries:
                wait_with_backoff(attempt, self._retry)
                continue

            raise DatabricksClientError(
                f"{method} {path} failed with status {response.status_code}: "
                f"{response.text}"
            )

        raise DatabricksClientError(f"Retries exhausted for {method} {path}")  # pragma: no cover

    # -- Jobs API 2.1 -------------------------------------------------------

    def list_jobs(self, limit: int = 25, offset: int = 0) -> list[JobInfo]:
        """List jobs in the workspace.

        Args:
            limit: Max jobs to return.
            offset: Pagination offset.

        Returns:
            List of ``JobInfo`` objects.
        """
        data = self._request("GET", "/api/2.1/jobs/list", params={"limit": limit, "offset": offset})
        jobs: list[JobInfo] = []
        for j in data.get("jobs", []):
            schedule_raw = j.get("settings", {}).get("schedule")
            schedule = schedule_raw.get("quartz_cron_expression") if schedule_raw else None
            jobs.append(
                JobInfo(
                    job_id=j["job_id"],
                    name=j.get("settings", {}).get("name", ""),
                    schedule=schedule,
                )
            )
        return jobs

    def run_job(self, job_id: int) -> int:
        """Trigger a one-time run of a job.

        Args:
            job_id: The job to run.

        Returns:
            The ``run_id`` of the triggered run.
        """
        data = self._request("POST", "/api/2.1/jobs/run-now", json={"job_id": job_id})
        return int(data["run_id"])

    def get_run(self, run_id: int) -> RunInfo:
        """Get the status of a job run.

        Args:
            run_id: The run to query.

        Returns:
            A ``RunInfo`` object.
        """
        data = self._request("GET", "/api/2.1/jobs/runs/get", params={"run_id": run_id})
        state = data.get("state", {})
        return RunInfo(
            run_id=data["run_id"],
            job_id=data.get("job_id", 0),
            state=state.get("life_cycle_state", "UNKNOWN"),
            start_time=str(data.get("start_time", "")),
            end_time=str(data.get("end_time", "")),
        )

    def get_run_output(self, run_id: int) -> str:
        """Retrieve the output / logs of a job run.

        Args:
            run_id: The run to query.

        Returns:
            Log output as a string.
        """
        data = self._request("GET", "/api/2.1/jobs/runs/get-output", params={"run_id": run_id})
        logs = data.get("notebook_output", {}).get("result", "")
        if not logs:
            logs = json.dumps(data.get("metadata", {}), indent=2)
        return str(logs)

    def cancel_run(self, run_id: int) -> None:
        """Cancel a running job run.

        Args:
            run_id: The run to cancel.
        """
        self._request("POST", "/api/2.1/jobs/runs/cancel", json={"run_id": run_id})

    # -- Clusters API 2.0 ---------------------------------------------------

    def list_clusters(self) -> list[ClusterInfo]:
        """List all clusters in the workspace.

        Returns:
            List of ``ClusterInfo`` objects.
        """
        data = self._request("GET", "/api/2.0/clusters/list")
        clusters: list[ClusterInfo] = []
        for c in data.get("clusters", []):
            clusters.append(
                ClusterInfo(
                    cluster_id=c["cluster_id"],
                    name=c.get("cluster_name", ""),
                    state=c.get("state", "UNKNOWN"),
                    num_workers=c.get("num_workers"),
                    spark_version=c.get("spark_version"),
                    creator=c.get("creator_user_name"),
                )
            )
        return clusters

    def get_cluster(self, cluster_id: str) -> ClusterInfo:
        """Get details of a single cluster.

        Args:
            cluster_id: The cluster to query.

        Returns:
            A ``ClusterInfo`` object.
        """
        c = self._request("GET", "/api/2.0/clusters/get", params={"cluster_id": cluster_id})
        return ClusterInfo(
            cluster_id=c["cluster_id"],
            name=c.get("cluster_name", ""),
            state=c.get("state", "UNKNOWN"),
            num_workers=c.get("num_workers"),
            spark_version=c.get("spark_version"),
            creator=c.get("creator_user_name"),
        )

    def start_cluster(self, cluster_id: str) -> None:
        """Start a terminated cluster.

        Args:
            cluster_id: The cluster to start.
        """
        self._request("POST", "/api/2.0/clusters/start", json={"cluster_id": cluster_id})

    def stop_cluster(self, cluster_id: str) -> None:
        """Stop a running cluster.

        Args:
            cluster_id: The cluster to stop.
        """
        self._request(
            "POST", "/api/2.0/clusters/delete", json={"cluster_id": cluster_id}
        )

    def resize_cluster(self, cluster_id: str, num_workers: int) -> None:
        """Resize a cluster to the given number of workers.

        Args:
            cluster_id: The cluster to resize.
            num_workers: New worker count.
        """
        self._request(
            "POST",
            "/api/2.0/clusters/resize",
            json={"cluster_id": cluster_id, "num_workers": num_workers},
        )

    # -- Workspace / Notebooks API -------------------------------------------

    def export_notebook(self, path: str, fmt: str = "SOURCE") -> str:
        """Export a notebook from the workspace.

        Args:
            path: Workspace path to the notebook.
            fmt: Export format (``SOURCE``, ``HTML``, ``JUPYTER``, ``DBC``).

        Returns:
            The notebook content as a string.
        """
        data = self._request(
            "GET",
            "/api/2.0/workspace/export",
            params={"path": path, "format": fmt, "direct_download": True},
        )
        return str(data.get("content", ""))

    def import_notebook(self, path: str, content: str, fmt: str = "SOURCE", language: str = "PYTHON") -> None:
        """Import a notebook into the workspace.

        Args:
            path: Destination workspace path.
            content: Base64-encoded notebook content.
            fmt: Import format.
            language: Notebook language.
        """
        self._request(
            "POST",
            "/api/2.0/workspace/import",
            json={
                "path": path,
                "content": content,
                "format": fmt,
                "language": language,
                "overwrite": True,
            },
        )

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http.close()
