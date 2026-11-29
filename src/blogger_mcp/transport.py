"""Transport selection and HTTP auth wiring for blogger-mcp.

STDIO is the local default (logs on stderr only). Streamable HTTP requires a
bearer token unless the explicit unsafe-dev-only flag is set.
"""

from __future__ import annotations

import argparse
import logging
from typing import TYPE_CHECKING

from fastmcp.server.auth import AuthProvider, StaticTokenVerifier

from blogger_mcp.config import Settings
from blogger_mcp.exceptions import ConfigurationError

if TYPE_CHECKING:
    from fastmcp import FastMCP

logger = logging.getLogger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI flags for transport selection and HTTP bind/auth."""
    parser = argparse.ArgumentParser(
        prog="blogger-mcp",
        description="Blogger MCP server (STDIO or Streamable HTTP).",
    )
    parser.add_argument(
        "--transport",
        choices=("stdio", "http"),
        default=None,
        help="MCP transport (default: env BLOGGER_MCP_TRANSPORT or stdio).",
    )
    parser.add_argument(
        "--host",
        default=None,
        help="HTTP bind host (default: BLOGGER_MCP_HOST / 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="HTTP bind port (default: BLOGGER_MCP_PORT / 8000).",
    )
    parser.add_argument(
        "--http-path",
        default=None,
        help="HTTP MCP path (default: BLOGGER_MCP_HTTP_PATH / /mcp).",
    )
    parser.add_argument(
        "--log-level",
        default=None,
        help="Log level for stderr logging (default: BLOGGER_MCP_LOG_LEVEL).",
    )
    parser.add_argument(
        "--http-auth-token",
        default=None,
        help="Bearer token required for HTTP mode (or BLOGGER_MCP_HTTP_AUTH_TOKEN).",
    )
    parser.add_argument(
        "--allow-unauthenticated-http",
        action="store_true",
        default=False,
        help=(
            "Unsafe dev-only: allow HTTP without a bearer token. "
            "Defaults off; refused in production-minded configs."
        ),
    )
    parser.add_argument(
        "--banner",
        action="store_true",
        default=False,
        help="Show the FastMCP startup banner (off by default to protect STDIO).",
    )
    return parser.parse_args(argv)


def apply_cli_overrides(settings: Settings, args: argparse.Namespace) -> Settings:
    """Return a copy of settings with CLI overrides applied."""
    updates: dict[str, object] = {}
    if args.transport is not None:
        updates["transport"] = args.transport
    if args.host is not None:
        updates["host"] = args.host
    if args.port is not None:
        updates["port"] = args.port
    if args.http_path is not None:
        updates["http_path"] = args.http_path
    if args.log_level is not None:
        updates["log_level"] = args.log_level
    if args.http_auth_token is not None:
        updates["http_auth_token"] = args.http_auth_token
    if args.allow_unauthenticated_http:
        updates["http_allow_unauthenticated"] = True
    if not updates:
        return settings
    return settings.model_copy(update=updates)


def build_http_auth(settings: Settings) -> AuthProvider | None:
    """Build FastMCP HTTP auth or refuse unauthenticated remote start.

    Returns:
        StaticTokenVerifier when ``http_auth_token`` is set.
        None only when ``http_allow_unauthenticated`` is explicitly true.

    Raises:
        ConfigurationError: HTTP mode without token and without unsafe flag.
    """
    token = (settings.http_auth_token or "").strip()
    if token:
        # Never log the token value.
        logger.info("HTTP auth enabled (bearer token from configuration)")
        return StaticTokenVerifier(
            tokens={
                token: {
                    "client_id": "blogger-mcp-http",
                    "scopes": ["mcp"],
                }
            }
        )

    if settings.http_allow_unauthenticated:
        logger.warning(
            "HTTP transport started WITHOUT authentication "
            "(BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED / --allow-unauthenticated-http). "
            "Do not expose this endpoint publicly."
        )
        return None

    raise ConfigurationError(
        "HTTP transport requires authentication. Set BLOGGER_MCP_HTTP_AUTH_TOKEN "
        "(or --http-auth-token), or pass --allow-unauthenticated-http for local "
        "dev only (defaults off)."
    )


def run_transport(
    server: FastMCP,
    settings: Settings,
    *,
    show_banner: bool = False,
) -> None:
    """Run the FastMCP server with the selected transport."""
    if settings.transport == "http":
        auth_enabled = getattr(server, "auth", None) is not None
        logger.info(
            "Starting Streamable HTTP on %s:%s path=%s (auth=%s)",
            settings.host,
            settings.port,
            settings.http_path,
            "bearer" if auth_enabled else "disabled",
        )
        server.run(
            transport="streamable-http",
            host=settings.host,
            port=settings.port,
            path=settings.http_path,
            show_banner=show_banner,
            log_level=settings.log_level.lower(),
        )
        return

    logger.info("Starting STDIO transport (logs on stderr only)")
    server.run(
        transport="stdio",
        show_banner=show_banner,
        log_level=settings.log_level.lower(),
    )
