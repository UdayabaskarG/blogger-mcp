"""Tests for FastMCP server creation and tool discovery."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

import pytest
from fastmcp.exceptions import ToolError

from blogger_mcp import __version__, server
from blogger_mcp.models import Blog
from blogger_mcp.server import ALL_TOOL_NAMES, STAGE4_TOOL_NAMES, create_server


def test_package_version() -> None:
    assert __version__ == "0.1.0"


def test_create_server_discovers_all_tools() -> None:
    mcp = create_server()
    tools = asyncio.run(mcp.list_tools())
    names = {tool.name for tool in tools}
    assert ALL_TOOL_NAMES <= names
    assert STAGE4_TOOL_NAMES <= names
    assert len(names) == len(ALL_TOOL_NAMES)


def test_call_list_blogs_via_mcp(mock_blogger_client: MagicMock) -> None:
    mock_blogger_client.list_blogs.return_value = [Blog(id="1", name="Demo")]
    mcp = create_server()
    result = asyncio.run(mcp.call_tool("blogger_list_blogs", {}))
    assert result.is_error is False
    assert result.structured_content is not None
    assert result.structured_content["blogs"][0]["id"] == "1"


def test_call_delete_page_without_confirm_errors(mock_blogger_client: MagicMock) -> None:
    mcp = create_server()
    with pytest.raises(ToolError):
        asyncio.run(
            mcp.call_tool(
                "blogger_delete_page",
                {"blog_id": "b1", "page_id": "pg1", "confirm": False},
            )
        )
    mock_blogger_client.delete_page.assert_not_called()


def test_call_publish_without_confirm_errors(mock_blogger_client: MagicMock) -> None:
    mcp = create_server()
    with pytest.raises(ToolError):
        asyncio.run(
            mcp.call_tool(
                "blogger_publish_post",
                {"blog_id": "b1", "post_id": "p1", "confirm": False},
            )
        )
    mock_blogger_client.publish_post.assert_not_called()


def test_main_runs_stdio(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple] = []

    class FakeServer:
        def run(self, *args: object, **kwargs: object) -> None:
            calls.append((args, kwargs))

    monkeypatch.setattr(
        server,
        "load_settings",
        lambda: type("S", (), {"transport": "stdio", "host": "127.0.0.1", "port": 8000})(),
    )
    monkeypatch.setattr(server, "create_server", lambda: FakeServer())
    server.main()
    assert calls
    assert calls[0][1].get("transport") == "stdio"
