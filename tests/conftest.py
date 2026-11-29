"""Shared pytest fixtures for blogger-mcp tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest

from blogger_mcp.config import Settings
from blogger_mcp.tools.deps import set_blogger_client_override


@pytest.fixture
def tmp_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    """Settings pointed at temp paths with env isolated from the developer machine."""
    secrets = tmp_path / "credentials.json"
    token = tmp_path / "token.json"
    secrets.write_text(
        '{"installed":{"client_id":"test.apps.googleusercontent.com",'
        '"client_secret":"test-secret","redirect_uris":["http://localhost"]}}',
        encoding="utf-8",
    )
    monkeypatch.setenv("GOOGLE_CLIENT_SECRETS_FILE", str(secrets))
    monkeypatch.setenv("GOOGLE_TOKEN_FILE", str(token))
    monkeypatch.setenv("BLOGGER_MCP_LOG_LEVEL", "WARNING")
    monkeypatch.delenv("BLOGGER_MCP_ACCOUNT_ID", raising=False)
    return Settings(
        _env_file=None,
        client_secrets_file=secrets,
        token_file=token,
        log_level="WARNING",
    )


@pytest.fixture
def mock_credentials() -> MagicMock:
    creds = MagicMock()
    creds.valid = True
    creds.expired = False
    creds.refresh_token = "refresh-token"
    creds.to_json.return_value = '{"token":"access","refresh_token":"refresh-token"}'
    return creds


@pytest.fixture
def mock_blogger_client() -> MagicMock:
    """Inject a MagicMock BloggerClient into tool deps; cleared after the test."""
    client = MagicMock()
    set_blogger_client_override(client)
    yield client
    set_blogger_client_override(None)


def make_http_error(status: int, message: str = "error", reason: str | None = None) -> Any:
    """Build a googleapiclient.errors.HttpError-like object for tests."""
    from googleapiclient.errors import HttpError

    resp = MagicMock()
    resp.status = status
    reason_obj = {"message": message}
    if reason:
        reason_obj["reason"] = reason
    error_item = f'{{"reason":"{reason}","message":"{message}"}}' if reason else "{}"
    content = f'{{"error":{{"message":"{message}","errors":[{error_item}]}}}}'.encode()
    return HttpError(resp=resp, content=content)
