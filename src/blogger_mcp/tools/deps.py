"""Shared dependencies for MCP tools (testable client injection)."""

from __future__ import annotations

from blogger_mcp.blogger_api import BloggerClient

_client_override: BloggerClient | None = None


def get_blogger_client() -> BloggerClient:
    """Return the active Blogger client (override or default OAuth-backed)."""
    if _client_override is not None:
        return _client_override
    return BloggerClient.from_default_auth()


def set_blogger_client_override(client: BloggerClient | None) -> None:
    """Override the client used by tools (tests). Pass ``None`` to clear."""
    global _client_override
    _client_override = client
