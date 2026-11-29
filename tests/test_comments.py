"""Tests for comment MCP tools."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.exceptions import NotFoundError
from blogger_mcp.models import Comment
from blogger_mcp.tools import comments


def test_list_comments(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_comments.return_value = (
        [Comment(id="c1", content="Hi", post_id="p1", blog_id="b1")],
        None,
    )
    result = comments.list_comments("b1", "p1")
    assert result["comments"][0]["id"] == "c1"
    assert result["next_page_token"] is None


def test_get_comment(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_comment.return_value = Comment(
        id="c1", content="Hi", post_id="p1", blog_id="b1"
    )
    result = comments.get_comment("b1", "p1", "c1")
    assert result["comment"]["content"] == "Hi"


def test_approve_comment(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.approve_comment.return_value = Comment(
        id="c1", status="live", post_id="p1", blog_id="b1"
    )
    result = comments.approve_comment("b1", "p1", "c1")
    assert result["approved"] is True
    mock_blogger_client.approve_comment.assert_called_once_with("b1", "p1", "c1")


def test_delete_comment_without_confirm(mock_blogger_client: MagicMock) -> None:
    result = comments.delete_comment("b1", "p1", "c1")
    assert result["deleted"] is False
    assert result["refused"] is True
    assert "confirm=true" in result["message"]
    mock_blogger_client.delete_comment.assert_not_called()


def test_delete_comment_with_confirm(mock_blogger_client: MagicMock) -> None:
    result = comments.delete_comment("b1", "p1", "c1", confirm=True)
    assert result["deleted"] is True
    mock_blogger_client.delete_comment.assert_called_once_with("b1", "p1", "c1")


def test_get_comment_not_found(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_comment.side_effect = NotFoundError("missing")
    with pytest.raises(NotFoundError):
        comments.get_comment("b1", "p1", "missing")
