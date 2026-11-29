"""Additional invalid-ID coverage at the tool / client boundary."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.blogger_api import BloggerClient
from blogger_mcp.exceptions import ValidationError
from blogger_mcp.tools import blogs, posts


def test_client_rejects_blank_blog_and_post_ids() -> None:
    client = BloggerClient(credentials=MagicMock(), service=MagicMock())
    with pytest.raises(ValidationError):
        client.get_blog("   ")
    with pytest.raises(ValidationError):
        client.get_post("b1", "")
    with pytest.raises(ValidationError):
        client.get_post("", "p1")


def test_tools_propagate_client_validation(
    mock_blogger_client: MagicMock,
) -> None:
    mock_blogger_client.get_blog.side_effect = ValidationError("blog_id is required")
    mock_blogger_client.get_post.side_effect = ValidationError("post_id is required")
    with pytest.raises(ValidationError):
        blogs.get_blog("   ")
    with pytest.raises(ValidationError):
        posts.get_post("b1", "   ")
