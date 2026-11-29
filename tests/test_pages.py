"""Tests for page MCP tools."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.exceptions import ValidationError
from blogger_mcp.models import Page
from blogger_mcp.tools import pages


def test_list_pages(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_pages.return_value = [Page(id="pg1", title="About", blog_id="b1")]
    result = pages.list_pages("b1")
    assert result["pages"][0]["id"] == "pg1"


def test_get_page(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_page.return_value = Page(id="pg1", title="About", blog_id="b1")
    result = pages.get_page("b1", "pg1")
    assert result["page"]["title"] == "About"


def test_create_page_is_draft(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.insert_page.return_value = Page(
        id="pg2", title="New", status="DRAFT", blog_id="b1"
    )
    result = pages.create_page("b1", "New", "<p>x</p>")
    assert result["created_as_draft"] is True
    assert mock_blogger_client.insert_page.call_args.kwargs["is_draft"] is True


def test_update_page(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.patch_page.return_value = Page(id="pg1", title="Updated", blog_id="b1")
    result = pages.update_page("b1", "pg1", title="Updated")
    assert result["page"]["title"] == "Updated"


def test_update_page_requires_fields(mock_blogger_client: MagicMock) -> None:
    with pytest.raises(ValidationError, match="at least one"):
        pages.update_page("b1", "pg1")
    mock_blogger_client.patch_page.assert_not_called()


def test_delete_page_without_confirm(mock_blogger_client: MagicMock) -> None:
    result = pages.delete_page("b1", "pg1", confirm=False)
    assert result["deleted"] is False
    assert result["refused"] is True
    assert "confirm=true" in result["message"]
    mock_blogger_client.delete_page.assert_not_called()


def test_delete_page_with_confirm(mock_blogger_client: MagicMock) -> None:
    result = pages.delete_page("b1", "pg1", confirm=True)
    assert result["deleted"] is True
    mock_blogger_client.delete_page.assert_called_once_with("b1", "pg1")
