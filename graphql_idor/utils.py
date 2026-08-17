"""
Shared utilities: HTTP client wrapper, auth header parsing, logging setup.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Optional

import requests

logger = logging.getLogger("graphql_idor")


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="[%(levelname)s] %(message)s",
    )


def parse_auth_header(raw: Optional[str]) -> dict:
    """
    Accepts a raw header string like 'Authorization: Bearer abc123'
    and returns a dict suitable for requests' headers param.
    """
    if not raw:
        return {}
    if ":" not in raw:
        raise ValueError(
            "Auth header must be in 'Header-Name: value' format, "
            "e.g. 'Authorization: Bearer <token>'"
        )
    name, value = raw.split(":", 1)
    return {name.strip(): value.strip()}


@dataclass
class RateLimiter:
    requests_per_second: float = 5.0
    _last_call: float = 0.0

    def wait(self) -> None:
        min_interval = 1.0 / self.requests_per_second
        elapsed = time.monotonic() - self._last_call
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
        self._last_call = time.monotonic()


class GraphQLClient:
    """Thin wrapper around requests for sending GraphQL POST queries."""

    def __init__(self, url: str, headers: Optional[dict] = None, rate_limit: float = 5.0):
        self.url = url
        self.session = requests.Session()
        if headers:
            self.session.headers.update(headers)
        self.session.headers.setdefault("Content-Type", "application/json")
        self.rate_limiter = RateLimiter(requests_per_second=rate_limit)

    def query(self, query: str, variables: Optional[dict] = None) -> dict:
        self.rate_limiter.wait()
        payload = {"query": query, "variables": variables or {}}
        resp = self.session.post(self.url, json=payload, timeout=15)
        resp.raise_for_status()
        return resp.json()
