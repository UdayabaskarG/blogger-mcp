"""Thin wrapper around the Google Blogger API v3 client.

Stage 1 stub — real API client lands in Stage 2.
"""

from __future__ import annotations

from typing import Any


class BloggerClient:
    """Client for Google Blogger API v3 operations."""

    def __init__(self, credentials: Any | None = None) -> None:
        self._credentials = credentials
        self._service: Any | None = None

    def build_service(self) -> Any:
        """Build and return the Blogger API service resource.

        Raises:
            NotImplementedError: Stage 1 stub.
        """
        raise NotImplementedError("Blogger API client is not implemented yet (Stage 2).")
