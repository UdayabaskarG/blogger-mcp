"""Google OAuth 2.0 helpers for Blogger API access.

Stage 1 stub — real OAuth flow lands in Stage 2.
"""

from __future__ import annotations

from typing import Any


def get_credentials() -> Any:
    """Return valid OAuth credentials, refreshing if needed.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("OAuth credential flow is not implemented yet (Stage 2).")


def authorize() -> Any:
    """Run the interactive OAuth authorization flow.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("OAuth authorization is not implemented yet (Stage 2).")
