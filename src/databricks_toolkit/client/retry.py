"""Retry logic with exponential backoff for HTTP requests."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import httpx

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})


@dataclass
class RetryConfig:
    """Configuration for retry behaviour.

    Args:
        max_retries: Maximum number of retry attempts.
        base_delay: Initial delay in seconds before the first retry.
        max_delay: Upper bound for the delay between retries.
        retryable_codes: HTTP status codes that trigger a retry.
    """

    max_retries: int = 3
    base_delay: float = 1.0
    max_delay: float = 30.0
    retryable_codes: frozenset[int] = field(default_factory=lambda: RETRYABLE_STATUS_CODES)


def should_retry(response: httpx.Response, config: RetryConfig) -> bool:
    """Determine whether a response warrants a retry.

    Args:
        response: The HTTP response to evaluate.
        config: Retry configuration.

    Returns:
        ``True`` if the status code is retryable.
    """
    return response.status_code in config.retryable_codes


def compute_delay(attempt: int, config: RetryConfig) -> float:
    """Compute the delay before the next retry using exponential backoff.

    Args:
        attempt: Zero-based attempt index.
        config: Retry configuration.

    Returns:
        Delay in seconds, capped at ``config.max_delay``.
    """
    delay = config.base_delay * (2**attempt)
    return min(delay, config.max_delay)


def wait_with_backoff(attempt: int, config: RetryConfig) -> None:
    """Sleep for the computed backoff delay.

    Args:
        attempt: Zero-based attempt index.
        config: Retry configuration.
    """
    delay = compute_delay(attempt, config)
    logger.info("Retry attempt %d — waiting %.1fs", attempt + 1, delay)
    time.sleep(delay)
