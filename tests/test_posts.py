"""Tests for post models and post MCP tools (incl. confirm gates)."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.exceptions import NotFoundError, RateLimitError, ValidationError
from blogger_mcp.models import Post
from blogger_mcp.tools import posts


def test_post_model_defaults() -> None:
    post = Post(id="123")
    assert post.id == "123"
    assert post.labels == []
    assert post.title is None


def test_post_from_api() -> None:
    post = Post.from_api(
        {
            "id": "p1",
            "title": "T",
            "blog": {"id": "b1"},
            "labels": ["x"],
            "selfLink": "https://example.com/self",
        }
    )
    assert post.blog_id == "b1"
    assert post.self_link == "https://example.com/self"
    assert post.labels == ["x"]


def test_list_posts(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_posts.return_value = (
        [Post(id="p1", title="Hello", blog_id="b1")],
        "next-token",
    )
    result = posts.list_posts("b1", status="draft")
    assert result["posts"][0]["id"] == "p1"
    assert result["next_page_token"] == "next-token"
    mock_blogger_client.list_posts.assert_called_once()


def test_get_post(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_post.return_value = Post(id="p1", title="Hello", blog_id="b1")
    result = posts.get_post("b1", "p1")
    assert result["post"]["title"] == "Hello"


def test_create_post_is_draft(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.insert_post.return_value = Post(
        id="p2", title="Draft", status="DRAFT", blog_id="b1"
    )
    result = posts.create_post("b1", "Draft", "<p>hi</p>", labels=["a"])
    assert result["created_as_draft"] is True
    assert result["post"]["id"] == "p2"
    kwargs = mock_blogger_client.insert_post.call_args
    assert kwargs.kwargs["is_draft"] is True
    assert kwargs.args[1]["title"] == "Draft"
    assert kwargs.args[1]["labels"] == ["a"]


def test_update_post(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.patch_post.return_value = Post(id="p1", title="New", blog_id="b1")
    result = posts.update_post("b1", "p1", title="New")
    assert result["post"]["title"] == "New"
    mock_blogger_client.patch_post.assert_called_once_with("b1", "p1", {"title": "New"})


def test_update_post_requires_fields(mock_blogger_client: MagicMock) -> None:
    with pytest.raises(ValidationError, match="at least one"):
        posts.update_post("b1", "p1")
    mock_blogger_client.patch_post.assert_not_called()


def test_publish_without_confirm_refused(mock_blogger_client: MagicMock) -> None:
    result = posts.publish_post("b1", "p1", confirm=False)
    assert result["published"] is False
    assert result["refused"] is True
    assert "confirm=true" in result["message"]
    mock_blogger_client.publish_post.assert_not_called()


def test_publish_with_confirm(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.publish_post.return_value = Post(
        id="p1", title="Live", status="LIVE", blog_id="b1"
    )
    result = posts.publish_post("b1", "p1", confirm=True)
    assert result["published"] is True
    mock_blogger_client.publish_post.assert_called_once()


def test_delete_without_confirm_refused(mock_blogger_client: MagicMock) -> None:
    result = posts.delete_post("b1", "p1")
    assert result["deleted"] is False
    assert result["refused"] is True
    assert "confirm=true" in result["message"]
    mock_blogger_client.delete_post.assert_not_called()


def test_delete_with_confirm(mock_blogger_client: MagicMock) -> None:
    result = posts.delete_post("b1", "p1", confirm=True)
    assert result["deleted"] is True
    mock_blogger_client.delete_post.assert_called_once_with("b1", "p1")


def test_get_post_not_found(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_post.side_effect = NotFoundError("missing")
    with pytest.raises(NotFoundError):
        posts.get_post("b1", "missing")


def test_list_posts_rate_limit(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_posts.side_effect = RateLimitError("quota", status_code=403)
    with pytest.raises(RateLimitError):
        posts.list_posts("b1")
