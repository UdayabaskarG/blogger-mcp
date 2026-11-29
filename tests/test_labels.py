"""Tests for label / search / URL helper MCP tools."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.exceptions import NotFoundError, ValidationError
from blogger_mcp.models import Post
from blogger_mcp.tools import labels


def test_list_labels(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_labels.return_value = ["alpha", "beta"]
    result = labels.list_labels("b1")
    assert result["labels"] == ["alpha", "beta"]
    mock_blogger_client.list_labels.assert_called_once_with("b1")


def test_get_post_url(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_post.return_value = Post(
        id="p1",
        blog_id="b1",
        url="https://example.blogspot.com/2020/01/hello.html",
    )
    result = labels.get_post_url("b1", "p1")
    assert result["url"].startswith("https://")


def test_get_post_url_missing(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_post.return_value = Post(id="p1", blog_id="b1", url=None)
    with pytest.raises(NotFoundError, match="no public URL"):
        labels.get_post_url("b1", "p1")


def test_search_posts(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.search_posts.return_value = [Post(id="p9", title="Match", blog_id="b1")]
    result = labels.search_posts("b1", "Match")
    assert result["posts"][0]["id"] == "p9"
    assert result["query"] == "Match"


def test_search_posts_empty_query(mock_blogger_client: MagicMock) -> None:
    with pytest.raises(ValidationError):
        labels.search_posts("b1", "   ")
    mock_blogger_client.search_posts.assert_not_called()
