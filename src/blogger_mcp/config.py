"""Configuration loading for blogger-mcp.

Stage 1 stub — real env / credentials loading lands in Stage 2.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the Blogger MCP server."""

    client_secrets_file: str = "credentials.json"
    token_file: str = "token.json"
    transport: str = "stdio"


def load_settings() -> Settings:
    """Load settings from environment / files.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("Settings loading is not implemented yet (Stage 2).")
