"""Tests for blog models and tool stubs."""

from __future__ import annotations

import pytest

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


def test_list_blogs_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        blogs.list_blogs()
