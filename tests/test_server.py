"""Tests for server entry stubs (Stage 1)."""

import pytest

from blogger_mcp import __version__, server


def test_package_version() -> None:
    assert __version__ == "0.1.0"


def test_create_server_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        server.create_server()


def test_main_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        server.main()
