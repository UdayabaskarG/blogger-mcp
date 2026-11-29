"""Tests for post models and tool stubs (Stage 2 / Stage 3 boundary)."""

from __future__ import annotations

import pytest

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


def test_list_posts_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        posts.list_posts("blog-id")
