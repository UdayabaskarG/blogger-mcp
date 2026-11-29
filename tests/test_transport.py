"""Tests for CLI transport selection and HTTP auth gates."""

from __future__ import annotations

import io
import logging
from unittest.mock import MagicMock

import pytest
from starlette.testclient import TestClient

from blogger_mcp.config import Settings, configure_logging
from blogger_mcp.exceptions import ConfigurationError
from blogger_mcp.server import create_server, main
from blogger_mcp.transport import (
    apply_cli_overrides,
    build_http_auth,
    parse_args,
    run_transport,
)


def test_parse_args_transport_and_http_flags() -> None:
    args = parse_args(
        [
            "--transport",
            "http",
            "--host",
            "0.0.0.0",
            "--port",
            "9001",
            "--http-auth-token",
            "secret",
            "--http-path",
            "/mcp",
        ]
    )
    assert args.transport == "http"
    assert args.host == "0.0.0.0"
    assert args.port == 9001
    assert args.http_auth_token == "secret"
    assert args.http_path == "/mcp"
    assert args.banner is False


def test_apply_cli_overrides() -> None:
    base = Settings(_env_file=None, transport="stdio")
    args = parse_args(["--transport", "http", "--port", "9000"])
    updated = apply_cli_overrides(base, args)
    assert updated.transport == "http"
    assert updated.port == 9000
    assert base.transport == "stdio"


def test_http_auth_requires_token() -> None:
    settings = Settings(
        _env_file=None,
        transport="http",
        http_auth_token=None,
        http_allow_unauthenticated=False,
    )
    with pytest.raises(ConfigurationError, match="requires authentication"):
        build_http_auth(settings)


def test_http_auth_builds_static_verifier() -> None:
    settings = Settings(_env_file=None, http_auth_token="super-secret")
    auth = build_http_auth(settings)
    assert auth is not None


def test_http_allow_unauthenticated_returns_none() -> None:
    settings = Settings(
        _env_file=None,
        http_auth_token=None,
        http_allow_unauthenticated=True,
    )
    assert build_http_auth(settings) is None


def test_http_endpoint_rejects_missing_and_bad_token() -> None:
    auth = build_http_auth(Settings(_env_file=None, http_auth_token="good-token"))
    mcp = create_server(auth=auth)
    app = mcp.http_app(transport="streamable-http", path="/mcp")

    with TestClient(app) as client:
        missing = client.get("/mcp")
        assert missing.status_code == 401

        bad = client.get("/mcp", headers={"Authorization": "Bearer wrong-token"})
        assert bad.status_code == 401

        # Valid token passes the auth gate (session errors are OK for bare GET).
        good = client.get("/mcp", headers={"Authorization": "Bearer good-token"})
        assert good.status_code != 401


def test_main_http_without_token_raises(
    monkeypatch: pytest.MonkeyPatch, tmp_settings: Settings
) -> None:
    monkeypatch.setenv("BLOGGER_MCP_TRANSPORT", "http")
    monkeypatch.delenv("BLOGGER_MCP_HTTP_AUTH_TOKEN", raising=False)
    monkeypatch.setenv("BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED", "false")
    with pytest.raises(ConfigurationError, match="requires authentication"):
        main(["--transport", "http"])


def test_main_stdio_calls_run_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple] = []

    monkeypatch.setattr(
        "blogger_mcp.server.load_settings",
        lambda: Settings(_env_file=None, transport="stdio", log_level="WARNING"),
    )

    def fake_run(server: object, settings: Settings, *, show_banner: bool = False) -> None:
        calls.append((settings.transport, show_banner, server))

    monkeypatch.setattr("blogger_mcp.server.run_transport", fake_run)
    main(["--transport", "stdio"])
    assert calls
    assert calls[0][0] == "stdio"
    assert calls[0][1] is False


def test_run_transport_stdio_invokes_server_run() -> None:
    server = MagicMock()
    settings = Settings(_env_file=None, transport="stdio", log_level="WARNING")
    run_transport(server, settings, show_banner=False)
    server.run.assert_called_once()
    kwargs = server.run.call_args.kwargs
    assert kwargs["transport"] == "stdio"
    assert kwargs["show_banner"] is False


def test_run_transport_http_invokes_streamable_http() -> None:
    server = MagicMock()
    server.auth = object()
    settings = Settings(
        _env_file=None,
        transport="http",
        host="127.0.0.1",
        port=8123,
        http_path="/mcp",
        log_level="INFO",
        http_auth_token="x",
    )
    run_transport(server, settings, show_banner=False)
    kwargs = server.run.call_args.kwargs
    assert kwargs["transport"] == "streamable-http"
    assert kwargs["host"] == "127.0.0.1"
    assert kwargs["port"] == 8123
    assert kwargs["path"] == "/mcp"


def test_configure_logging_uses_stderr_not_stdout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr("blogger_mcp.config.sys.stdout", stdout)
    monkeypatch.setattr("blogger_mcp.config.sys.stderr", stderr)

    configure_logging("INFO")
    logging.getLogger("blogger_mcp.test_transport").info("hello-stderr-only")

    assert "hello-stderr-only" in stderr.getvalue()
    assert "hello-stderr-only" not in stdout.getvalue()
