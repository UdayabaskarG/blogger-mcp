"""Configuration loading for blogger-mcp.

Settings come from environment variables and an optional ``.env`` file.
Secrets are never committed; only paths and non-secret defaults live here.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from blogger_mcp.exceptions import ConfigurationError

# Minimum Blogger scope for read/write management.
BLOGGER_SCOPE = "https://www.googleapis.com/auth/blogger"
BLOGGER_READONLY_SCOPE = "https://www.googleapis.com/auth/blogger.readonly"

TransportName = Literal["stdio", "http"]


class Settings(BaseSettings):
    """Runtime settings for the Blogger MCP server.

    Extensible for future multi-account auth: ``account_id`` selects which
    local token file / credential set to use without changing call sites.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    client_secrets_file: Path = Field(
        default=Path("credentials.json"),
        validation_alias="GOOGLE_CLIENT_SECRETS_FILE",
        description="Path to OAuth client secrets JSON from Google Cloud Console.",
    )
    token_file: Path = Field(
        default=Path("token.json"),
        validation_alias="GOOGLE_TOKEN_FILE",
        description="Path to store/refresh the local OAuth token.",
    )
    transport: TransportName = Field(
        default="stdio",
        validation_alias="BLOGGER_MCP_TRANSPORT",
    )
    log_level: str = Field(
        default="INFO",
        validation_alias="BLOGGER_MCP_LOG_LEVEL",
    )
    host: str = Field(
        default="127.0.0.1",
        validation_alias="BLOGGER_MCP_HOST",
        description="Bind host for Streamable HTTP transport.",
    )
    port: int = Field(
        default=8000,
        validation_alias="BLOGGER_MCP_PORT",
        description="Bind port for Streamable HTTP transport.",
    )
    http_path: str = Field(
        default="/mcp",
        validation_alias="BLOGGER_MCP_HTTP_PATH",
        description="URL path for the Streamable HTTP MCP endpoint.",
    )
    http_auth_token: str | None = Field(
        default=None,
        validation_alias="BLOGGER_MCP_HTTP_AUTH_TOKEN",
        description="Bearer token required for HTTP mode. Never commit real values.",
    )
    http_allow_unauthenticated: bool = Field(
        default=False,
        validation_alias="BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED",
        description="Unsafe dev-only: allow HTTP without a bearer token (default off).",
    )
    account_id: str = Field(
        default="default",
        validation_alias="BLOGGER_MCP_ACCOUNT_ID",
        description="Local account key for future multi-account token isolation.",
    )
    oauth_scopes: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: [BLOGGER_SCOPE],
        validation_alias="BLOGGER_MCP_OAUTH_SCOPES",
        description="OAuth scopes. Default is the minimum Blogger read/write scope.",
    )

    @field_validator("oauth_scopes", mode="before")
    @classmethod
    def _split_scopes(cls, value: object) -> object:
        if isinstance(value, str):
            return [part.strip() for part in value.split(",") if part.strip()]
        return value

    @field_validator("log_level")
    @classmethod
    def _normalize_log_level(cls, value: str) -> str:
        return value.upper()

    def resolved_token_file(self) -> Path:
        """Token path, optionally namespaced by ``account_id`` for multi-account."""
        if self.account_id == "default":
            return self.token_file
        stem = self.token_file.stem
        suffix = self.token_file.suffix or ".json"
        return self.token_file.with_name(f"{stem}.{self.account_id}{suffix}")


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging to stderr (never to stdout — STDIO MCP uses stdout)."""
    root = logging.getLogger()
    root.handlers.clear()
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s"))
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))


def load_settings(*, env_file: str | Path | None = ".env") -> Settings:
    """Load settings from the environment and optional ``.env`` file.

    Raises:
        ConfigurationError: If settings cannot be parsed.
    """
    try:
        if env_file is None:
            settings = Settings(_env_file=None)
        else:
            settings = Settings(_env_file=env_file)
    except Exception as exc:  # noqa: BLE001 — surface as ConfigurationError
        raise ConfigurationError(f"Failed to load settings: {exc}") from exc

    configure_logging(settings.log_level)
    return settings
