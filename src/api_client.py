"""Minimal API client with bounded retries.

Pattern shown: retry only transient failures (connection errors, 502/503/504),
never retry a real 4xx, and attach evidence to the final failure so triage
starts from facts instead of a bare assertion.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable

TRANSIENT_STATUSES = {502, 503, 504}


@dataclass
class Response:
    status: int
    body: Any = None


@dataclass
class ApiError(Exception):
    message: str
    status: int | None = None
    attempts: int = 1
    evidence: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.message} (status={self.status}, attempts={self.attempts})"


class ApiClient:
    def __init__(
        self,
        base_url: str,
        transport: Callable[[str, str, dict | None], Response],
        max_attempts: int = 3,
        backoff_seconds: float = 0.1,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.transport = transport
        self.max_attempts = max_attempts
        self.backoff_seconds = backoff_seconds
        self.sleep = sleep

    def get(self, path: str) -> Response:
        return self._request("GET", path, None)

    def post(self, path: str, payload: dict) -> Response:
        return self._request("POST", path, payload)

    def _request(self, method: str, path: str, payload: dict | None) -> Response:
        url = f"{self.base_url}/{path.lstrip('/')}"
        last_error: ApiError | None = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                response = self.transport(method, url, payload)
            except ConnectionError as exc:
                last_error = ApiError(
                    f"Connection failed for {method} {url}: {exc}",
                    attempts=attempt,
                    evidence={"url": url, "error": str(exc)},
                )
            else:
                if response.status < 400:
                    return response
                last_error = ApiError(
                    f"{method} {url} returned {response.status}",
                    status=response.status,
                    attempts=attempt,
                    evidence={"url": url, "body": str(response.body)[:200]},
                )
                if response.status not in TRANSIENT_STATUSES:
                    raise last_error
            if attempt < self.max_attempts:
                self.sleep(self.backoff_seconds * attempt)
        assert last_error is not None
        raise last_error
