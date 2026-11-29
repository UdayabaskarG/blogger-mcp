"""Tests for configuration loading."""

from __future__ import annotations

from pathlib import Path

import pytest

from blogger_mcp.config import BLOGGER_SCOPE, Settings, load_settings


def test_load_settings_from_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = tmp_path / "creds.json"
    token = tmp_path / "tok.json"
    monkeypatch.setenv("GOOGLE_CLIENT_SECRETS_FILE", str(secrets))
    monkeypatch.setenv("GOOGLE_TOKEN_FILE", str(token))
    monkeypatch.setenv("BLOGGER_MCP_TRANSPORT", "stdio")
    monkeypatch.setenv("BLOGGER_MCP_LOG_LEVEL", "DEBUG")

    settings = load_settings(env_file=None)
    assert settings.client_secrets_file == secrets
    assert settings.token_file == token
    assert settings.transport == "stdio"
    assert settings.log_level == "DEBUG"
    assert settings.oauth_scopes == [BLOGGER_SCOPE]


def test_oauth_scopes_from_csv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "BLOGGER_MCP_OAUTH_SCOPES",
        "https://www.googleapis.com/auth/blogger.readonly",
    )
    settings = Settings(_env_file=None)
    assert settings.oauth_scopes == ["https://www.googleapis.com/auth/blogger.readonly"]


def test_resolved_token_file_namespaced(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        token_file=tmp_path / "token.json",
        account_id="work",
    )
    assert settings.resolved_token_file() == tmp_path / "token.work.json"
