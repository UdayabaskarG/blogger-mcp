"""Tests for blog models and blog MCP tools."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.exceptions import AuthenticationError, NetworkError, RateLimitError
from blogger_mcp.models import Blog, Page
from blogger_mcp.tools import blogs


def test_blog_model() -> None:
    blog = Blog(id="1", name="Demo", url="https://example.blogspot.com/")
    assert blog.id == "1"
    assert blog.name == "Demo"


def test_blog_from_api() -> None:
    blog = Blog.from_api({"id": "9", "name": "N", "selfLink": "https://example/self"})
    assert blog.id == "9"
    assert blog.self_link == "https://example/self"


def test_page_from_api() -> None:
    page = Page.from_api({"id": "pg", "title": "About", "blog": {"id": "b1"}})
    assert page.blog_id == "b1"


def test_list_blogs(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_blogs.return_value = [
        Blog(id="1", name="Demo", url="https://example.blogspot.com/")
    ]
    result = blogs.list_blogs()
    assert result["blogs"][0]["id"] == "1"
    assert result["blogs"][0]["name"] == "Demo"


def test_get_blog(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_blog.return_value = Blog(id="1", name="Demo")
    result = blogs.get_blog("1")
    assert result["blog"]["id"] == "1"
    mock_blogger_client.get_blog.assert_called_once_with("1")


def test_list_blogs_auth_failure(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_blogs.side_effect = AuthenticationError("no token")
    with pytest.raises(AuthenticationError):
        blogs.list_blogs()


def test_get_blog_rate_limit(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_blog.side_effect = RateLimitError("slow down", status_code=429)
    with pytest.raises(RateLimitError):
        blogs.get_blog("1")


def test_get_blog_network_error(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_blog.side_effect = NetworkError("offline")
    with pytest.raises(NetworkError):
        blogs.get_blog("1")
