"""Tests for local OAuth provider (mocked Google libraries)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from blogger_mcp.auth import LocalOAuthProvider, authorize, get_credentials
from blogger_mcp.config import Settings
from blogger_mcp.exceptions import AuthenticationError, ConfigurationError


def _provider(settings: Settings) -> LocalOAuthProvider:
    return LocalOAuthProvider.from_settings(settings)


def test_get_credentials_returns_valid_token(
    tmp_settings: Settings, mock_credentials: MagicMock
) -> None:
    provider = _provider(tmp_settings)
    with patch.object(provider, "_load_token", return_value=mock_credentials):
        creds = provider.get_credentials()
    assert creds is mock_credentials


def test_get_credentials_refreshes_expired_token(
    tmp_settings: Settings, mock_credentials: MagicMock
) -> None:
    mock_credentials.valid = False
    mock_credentials.expired = True
    mock_credentials.refresh_token = "refresh-token"

    provider = _provider(tmp_settings)
    with (
        patch.object(provider, "_load_token", return_value=mock_credentials),
        patch("blogger_mcp.auth.Request") as request_cls,
        patch.object(provider, "_save_token") as save,
    ):

        def _refresh(_request: object) -> None:
            mock_credentials.valid = True

        mock_credentials.refresh.side_effect = _refresh
        creds = provider.get_credentials()
        mock_credentials.refresh.assert_called_once()
        request_cls.assert_called_once()
        save.assert_called_once_with(mock_credentials)
    assert creds is mock_credentials


def test_refresh_failure_raises_authentication_error(
    tmp_settings: Settings, mock_credentials: MagicMock
) -> None:
    mock_credentials.valid = False
    mock_credentials.expired = True
    mock_credentials.refresh_token = "refresh-token"
    mock_credentials.refresh.side_effect = RuntimeError("network boom")

    provider = _provider(tmp_settings)
    with (
        patch.object(provider, "_load_token", return_value=mock_credentials),
        patch("blogger_mcp.auth.Request"),
    ):
        with pytest.raises(AuthenticationError, match="refresh"):
            provider.get_credentials()


def test_authorize_missing_secrets_raises(tmp_settings: Settings) -> None:
    tmp_settings.client_secrets_file.unlink()
    provider = _provider(tmp_settings)
    with pytest.raises(ConfigurationError, match="client secrets"):
        provider.authorize()


def test_authorize_success_saves_token(tmp_settings: Settings, mock_credentials: MagicMock) -> None:
    provider = _provider(tmp_settings)
    flow = MagicMock()
    flow.run_local_server.return_value = mock_credentials

    with patch("blogger_mcp.auth.InstalledAppFlow.from_client_secrets_file", return_value=flow):
        creds = provider.authorize()

    assert creds is mock_credentials
    assert tmp_settings.token_file.is_file()
    # Token file must not be empty; content is mocked JSON (never log it in asserts loudly).
    assert tmp_settings.token_file.stat().st_size > 0


def test_authorize_flow_failure_raises(tmp_settings: Settings) -> None:
    provider = _provider(tmp_settings)
    with patch(
        "blogger_mcp.auth.InstalledAppFlow.from_client_secrets_file",
        side_effect=RuntimeError("consent denied"),
    ):
        with pytest.raises(AuthenticationError, match="authorization failed"):
            provider.authorize()


def test_module_helpers_delegate(tmp_settings: Settings, mock_credentials: MagicMock) -> None:
    with patch("blogger_mcp.auth.get_auth_provider") as get_provider:
        provider = MagicMock()
        provider.get_credentials.return_value = mock_credentials
        provider.authorize.return_value = mock_credentials
        get_provider.return_value = provider

        assert get_credentials(tmp_settings) is mock_credentials
        assert authorize(tmp_settings) is mock_credentials
