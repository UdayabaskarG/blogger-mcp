"""Tests for auth stubs (Stage 1)."""

import pytest

from blogger_mcp import auth


def test_get_credentials_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        auth.get_credentials()


def test_authorize_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        auth.authorize()
