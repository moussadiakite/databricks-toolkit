"""Tests for retry logic."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from databricks_toolkit.client.retry import (
    RetryConfig,
    compute_delay,
    should_retry,
    wait_with_backoff,
)


class TestShouldRetry:
    def test_retryable_429(self) -> None:
        response = MagicMock()
        response.status_code = 429
        assert should_retry(response, RetryConfig()) is True

    def test_retryable_503(self) -> None:
        response = MagicMock()
        response.status_code = 503
        assert should_retry(response, RetryConfig()) is True

    def test_not_retryable_400(self) -> None:
        response = MagicMock()
        response.status_code = 400
        assert should_retry(response, RetryConfig()) is False

    def test_not_retryable_404(self) -> None:
        response = MagicMock()
        response.status_code = 404
        assert should_retry(response, RetryConfig()) is False


class TestComputeDelay:
    def test_first_attempt(self) -> None:
        config = RetryConfig(base_delay=1.0)
        assert compute_delay(0, config) == 1.0

    def test_second_attempt(self) -> None:
        config = RetryConfig(base_delay=1.0)
        assert compute_delay(1, config) == 2.0

    def test_third_attempt(self) -> None:
        config = RetryConfig(base_delay=1.0)
        assert compute_delay(2, config) == 4.0

    def test_capped_at_max(self) -> None:
        config = RetryConfig(base_delay=1.0, max_delay=5.0)
        assert compute_delay(10, config) == 5.0


class TestWaitWithBackoff:
    @patch("databricks_toolkit.client.retry.time.sleep")
    def test_calls_sleep(self, mock_sleep: MagicMock) -> None:
        config = RetryConfig(base_delay=0.5)
        wait_with_backoff(0, config)
        mock_sleep.assert_called_once_with(0.5)
