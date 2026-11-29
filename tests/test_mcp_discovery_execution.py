"""MCP discovery and execution validation (mocked BloggerClient).

Uses FastMCP ``list_tools`` / ``call_tool`` against ``create_server()`` —
no real Google credentials or network.
"""

from __future__ import annotations

import asyncio
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ValidationError as FastMCPValidationError

from blogger_mcp.exceptions import NetworkError, NotFoundError, RateLimitError
from blogger_mcp.models import Blog, Comment, Page, Post
from blogger_mcp.server import ALL_TOOL_NAMES, create_server

# FastMCP may raise ToolError (runtime) or ValidationError (bad args / schema).
_MCPClientError = (ToolError, FastMCPValidationError)


def _run(coro: Any) -> Any:
    return asyncio.run(coro)


def test_mcp_discovers_exactly_registered_tools() -> None:
    """Acceptance: MCP tool discovery lists every registered tool (and only those)."""
    mcp = create_server()
    tools = _run(mcp.list_tools())
    names = {tool.name for tool in tools}
    assert names == ALL_TOOL_NAMES

    # Each tool exposes a name, description, and JSON Schema parameters.
    by_name = {tool.name: tool for tool in tools}
    for name in ALL_TOOL_NAMES:
        tool = by_name[name]
        assert tool.description
        assert tool.parameters is not None
        assert tool.parameters.get("type") == "object"


def test_mcp_discovery_core_tools_have_expected_params() -> None:
    mcp = create_server()
    tools = {t.name: t for t in _run(mcp.list_tools())}

    create_props = tools["blogger_create_post"].parameters["properties"]
    assert "blog_id" in create_props
    assert "title" in create_props
    assert "content" in create_props

    publish_props = tools["blogger_publish_post"].parameters["properties"]
    assert "confirm" in publish_props

    delete_props = tools["blogger_delete_post"].parameters["properties"]
    assert "confirm" in delete_props


def test_mcp_execute_list_and_get_blog(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_blogs.return_value = [
        Blog(id="b1", name="Demo", url="https://example.blogspot.com/")
    ]
    mock_blogger_client.get_blog.return_value = Blog(id="b1", name="Demo")
    mcp = create_server()

    listed = _run(mcp.call_tool("blogger_list_blogs", {}))
    assert listed.is_error is False
    assert listed.structured_content["blogs"][0]["id"] == "b1"

    got = _run(mcp.call_tool("blogger_get_blog", {"blog_id": "b1"}))
    assert got.structured_content["blog"]["name"] == "Demo"


def test_mcp_execute_post_lifecycle(mock_blogger_client: MagicMock) -> None:
    """Acceptance: list/get/create draft/update/publish/delete via MCP call_tool."""
    mock_blogger_client.list_posts.return_value = (
        [Post(id="p1", title="Hello", blog_id="b1", status="DRAFT")],
        None,
    )
    mock_blogger_client.get_post.return_value = Post(
        id="p1", title="Hello", blog_id="b1", content="<p>x</p>"
    )
    mock_blogger_client.insert_post.return_value = Post(
        id="p2", title="Draft", blog_id="b1", status="DRAFT"
    )
    mock_blogger_client.patch_post.return_value = Post(
        id="p2", title="Updated", blog_id="b1", status="DRAFT"
    )
    mock_blogger_client.publish_post.return_value = Post(
        id="p2", title="Updated", blog_id="b1", status="LIVE"
    )

    mcp = create_server()

    listed = _run(mcp.call_tool("blogger_list_posts", {"blog_id": "b1"}))
    assert listed.structured_content["posts"][0]["id"] == "p1"

    got = _run(mcp.call_tool("blogger_get_post", {"blog_id": "b1", "post_id": "p1"}))
    assert got.structured_content["post"]["title"] == "Hello"

    created = _run(
        mcp.call_tool(
            "blogger_create_post",
            {"blog_id": "b1", "title": "Draft", "content": "<p>hi</p>"},
        )
    )
    assert created.structured_content["created_as_draft"] is True
    assert mock_blogger_client.insert_post.call_args.kwargs["is_draft"] is True

    updated = _run(
        mcp.call_tool(
            "blogger_update_post",
            {"blog_id": "b1", "post_id": "p2", "title": "Updated"},
        )
    )
    assert updated.structured_content["post"]["title"] == "Updated"

    published = _run(
        mcp.call_tool(
            "blogger_publish_post",
            {"blog_id": "b1", "post_id": "p2", "confirm": True},
        )
    )
    assert published.structured_content["published"] is True

    deleted = _run(
        mcp.call_tool(
            "blogger_delete_post",
            {"blog_id": "b1", "post_id": "p2", "confirm": True},
        )
    )
    assert deleted.structured_content["deleted"] is True
    mock_blogger_client.delete_post.assert_called_once_with("b1", "p2")


def test_mcp_get_post_supports_draft_posts(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.get_post.return_value = Post(
        id="draft-1",
        title="Draft title",
        blog_id="b1",
        status="DRAFT",
    )
    mcp = create_server()

    got = _run(mcp.call_tool("blogger_get_post", {"blog_id": "b1", "post_id": "draft-1"}))
    assert got.is_error is False
    assert got.structured_content["post"]["status"] == "DRAFT"


def test_mcp_execute_pages_comments_labels(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_pages.return_value = [Page(id="pg1", title="About", blog_id="b1")]
    mock_blogger_client.get_page.return_value = Page(id="pg1", title="About", blog_id="b1")
    mock_blogger_client.insert_page.return_value = Page(
        id="pg2", title="New", blog_id="b1", status="DRAFT"
    )
    mock_blogger_client.list_comments.return_value = (
        [Comment(id="c1", content="Hi", blog_id="b1", post_id="p1")],
        None,
    )
    mock_blogger_client.get_comment.return_value = Comment(
        id="c1", content="Hi", blog_id="b1", post_id="p1"
    )
    mock_blogger_client.approve_comment.return_value = Comment(
        id="c1", status="live", blog_id="b1", post_id="p1"
    )
    mock_blogger_client.list_labels.return_value = ["alpha"]
    mock_blogger_client.search_posts.return_value = [Post(id="p9", title="Match", blog_id="b1")]
    mock_blogger_client.get_post.return_value = Post(
        id="p1",
        blog_id="b1",
        url="https://example.blogspot.com/p/hello.html",
    )

    mcp = create_server()

    assert (
        _run(mcp.call_tool("blogger_list_pages", {"blog_id": "b1"})).structured_content["pages"][0][
            "id"
        ]
        == "pg1"
    )
    assert (
        _run(
            mcp.call_tool("blogger_get_page", {"blog_id": "b1", "page_id": "pg1"})
        ).structured_content["page"]["title"]
        == "About"
    )
    created = _run(
        mcp.call_tool(
            "blogger_create_page",
            {"blog_id": "b1", "title": "New", "content": "<p>x</p>"},
        )
    )
    assert created.structured_content["created_as_draft"] is True

    comments = _run(mcp.call_tool("blogger_list_comments", {"blog_id": "b1", "post_id": "p1"}))
    assert comments.structured_content["comments"][0]["id"] == "c1"
    approved = _run(
        mcp.call_tool(
            "blogger_approve_comment",
            {"blog_id": "b1", "post_id": "p1", "comment_id": "c1"},
        )
    )
    assert approved.structured_content["approved"] is True

    labels = _run(mcp.call_tool("blogger_list_labels", {"blog_id": "b1"}))
    assert labels.structured_content["labels"] == ["alpha"]
    searched = _run(mcp.call_tool("blogger_search_posts", {"blog_id": "b1", "query": "Match"}))
    assert searched.structured_content["posts"][0]["id"] == "p9"
    url = _run(mcp.call_tool("blogger_get_post_url", {"blog_id": "b1", "post_id": "p1"}))
    assert url.structured_content["url"].startswith("https://")


def test_mcp_publish_and_delete_require_confirm(mock_blogger_client: MagicMock) -> None:
    mcp = create_server()
    publish = _run(
        mcp.call_tool(
            "blogger_publish_post",
            {"blog_id": "b1", "post_id": "p1", "confirm": False},
        )
    )
    assert publish.is_error is False
    assert publish.structured_content["published"] is False
    assert publish.structured_content["refused"] is True
    assert "confirm=true" in publish.structured_content["message"]

    deleted_post = _run(
        mcp.call_tool(
            "blogger_delete_post",
            {"blog_id": "b1", "post_id": "p1", "confirm": False},
        )
    )
    assert deleted_post.is_error is False
    assert deleted_post.structured_content["deleted"] is False
    assert deleted_post.structured_content["refused"] is True

    deleted_page = _run(
        mcp.call_tool(
            "blogger_delete_page",
            {"blog_id": "b1", "page_id": "pg1", "confirm": False},
        )
    )
    assert deleted_page.is_error is False
    assert deleted_page.structured_content["deleted"] is False
    assert deleted_page.structured_content["refused"] is True

    deleted_comment = _run(
        mcp.call_tool(
            "blogger_delete_comment",
            {
                "blog_id": "b1",
                "post_id": "p1",
                "comment_id": "c1",
                "confirm": False,
            },
        )
    )
    assert deleted_comment.is_error is False
    assert deleted_comment.structured_content["deleted"] is False
    assert deleted_comment.structured_content["refused"] is True
    mock_blogger_client.publish_post.assert_not_called()
    mock_blogger_client.delete_post.assert_not_called()
    mock_blogger_client.delete_page.assert_not_called()
    mock_blogger_client.delete_comment.assert_not_called()


def test_mcp_invalid_ids_surface_as_tool_errors(mock_blogger_client: MagicMock) -> None:
    """Empty / unknown IDs fail schema validation or map to ToolError."""
    mock_blogger_client.get_blog.side_effect = NotFoundError("missing")
    mcp = create_server()

    with pytest.raises(_MCPClientError):
        _run(mcp.call_tool("blogger_get_blog", {"blog_id": ""}))

    with pytest.raises(_MCPClientError):
        _run(mcp.call_tool("blogger_get_post", {"blog_id": "b1", "post_id": ""}))

    with pytest.raises(ToolError):
        _run(mcp.call_tool("blogger_get_blog", {"blog_id": "missing-blog"}))


def test_mcp_rate_limit_and_network_errors(mock_blogger_client: MagicMock) -> None:
    mcp = create_server()

    mock_blogger_client.list_blogs.side_effect = RateLimitError("quota", status_code=429)
    with pytest.raises(ToolError):
        _run(mcp.call_tool("blogger_list_blogs", {}))

    mock_blogger_client.list_blogs.side_effect = NetworkError("offline")
    with pytest.raises(ToolError):
        _run(mcp.call_tool("blogger_list_blogs", {}))
