"""Blog MCP tools — list and get (Blogger API v3)."""

from __future__ import annotations

from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field

from blogger_mcp.tools.deps import get_blogger_client
from blogger_mcp.tools.serialize import model_to_dict


def list_blogs() -> dict[str, Any]:
    """List blogs for the authenticated Google user (Blogs.listByUser self)."""
    client = get_blogger_client()
    blogs = client.list_blogs()
    return {"blogs": [model_to_dict(blog) for blog in blogs]}


def get_blog(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
) -> dict[str, Any]:
    """Get a single blog by ID (Blogs.get)."""
    client = get_blogger_client()
    blog = client.get_blog(blog_id)
    return {"blog": model_to_dict(blog)}


def register_blog_tools(mcp: FastMCP) -> None:
    """Register blog tools on a FastMCP server for discovery."""
    mcp.tool(
        list_blogs,
        name="blogger_list_blogs",
        description="List blogs owned or authored by the authenticated user.",
        tags={"blogs"},
    )
    mcp.tool(
        get_blog,
        name="blogger_get_blog",
        description="Get a Blogger blog by its blog ID.",
        tags={"blogs"},
    )
