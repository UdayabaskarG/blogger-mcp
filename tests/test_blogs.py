"""Tests for blog tool stubs and models (Stage 1)."""

import pytest

from blogger_mcp.models import Blog
from blogger_mcp.tools import blogs


def test_blog_model() -> None:
    blog = Blog(id="1", name="Demo", url="https://example.blogspot.com/")
    assert blog.id == "1"
    assert blog.name == "Demo"


def test_list_blogs_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        blogs.list_blogs()
