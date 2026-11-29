"""Tests for post tool stubs and models (Stage 1)."""

import pytest

from blogger_mcp.models import Post
from blogger_mcp.tools import posts


def test_post_model_defaults() -> None:
    post = Post(id="123")
    assert post.id == "123"
    assert post.labels == []
    assert post.title is None


def test_list_posts_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        posts.list_posts("blog-id")
