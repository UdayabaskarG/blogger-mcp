"""Comment MCP tools — only Blogger API v3–supported comment methods.

Implemented (official reference):
- Comments.list, Comments.get, Comments.approve, Comments.delete

Available in the API but not exposed as MCP tools in Stage 4:
- Comments.listByBlog (cross-post listing)
- Comments.markAsSpam
- Comments.removeContent
"""

from __future__ import annotations

from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field

from blogger_mcp.tools.deps import get_blogger_client
from blogger_mcp.tools.serialize import model_to_dict


def list_comments(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    max_results: Annotated[
        int | None,
        Field(default=None, ge=1, le=500, description="Maximum comments to return."),
    ] = None,
    page_token: Annotated[
        str | None,
        Field(default=None, description="Pagination token from a previous list call."),
    ] = None,
    status: Annotated[
        str | None,
        Field(
            default=None,
            description="Optional comment status filter if supported by Comments.list.",
        ),
    ] = None,
) -> dict[str, Any]:
    """List comments on a post (Comments.list)."""
    client = get_blogger_client()
    comments, next_token = client.list_comments(
        blog_id,
        post_id,
        max_results=max_results,
        page_token=page_token,
        status=status,
    )
    return {
        "comments": [model_to_dict(comment) for comment in comments],
        "next_page_token": next_token,
    }


def get_comment(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    comment_id: Annotated[str, Field(min_length=1, description="Blogger comment ID")],
) -> dict[str, Any]:
    """Get a single comment (Comments.get)."""
    client = get_blogger_client()
    comment = client.get_comment(blog_id, post_id, comment_id)
    return {"comment": model_to_dict(comment)}


def approve_comment(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    comment_id: Annotated[str, Field(min_length=1, description="Blogger comment ID")],
) -> dict[str, Any]:
    """Mark a comment as not spam (Comments.approve)."""
    client = get_blogger_client()
    comment = client.approve_comment(blog_id, post_id, comment_id)
    return {"comment": model_to_dict(comment), "approved": True}


def delete_comment(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    comment_id: Annotated[str, Field(min_length=1, description="Blogger comment ID")],
    confirm: Annotated[
        bool,
        Field(
            default=False,
            description="Must be true to delete. Refuses otherwise.",
        ),
    ] = False,
) -> dict[str, Any]:
    """Delete a comment (Comments.delete). Requires ``confirm=true``."""
    if not confirm:
        return {
            "deleted": False,
            "refused": True,
            "message": "blogger_delete_comment refused: set confirm=true to delete this comment.",
            "blog_id": blog_id,
            "post_id": post_id,
            "comment_id": comment_id,
            "requires_confirm": True,
        }
    client = get_blogger_client()
    client.delete_comment(blog_id, post_id, comment_id)
    return {
        "deleted": True,
        "blog_id": blog_id,
        "post_id": post_id,
        "comment_id": comment_id,
    }


def register_comment_tools(mcp: FastMCP) -> None:
    """Register comment tools on a FastMCP server for discovery."""
    mcp.tool(
        list_comments,
        name="blogger_list_comments",
        description="List comments for a post (Blogger API Comments.list).",
        tags={"comments"},
    )
    mcp.tool(
        get_comment,
        name="blogger_get_comment",
        description="Get a single comment by blog, post, and comment ID.",
        tags={"comments"},
    )
    mcp.tool(
        approve_comment,
        name="blogger_approve_comment",
        description="Mark a comment as not spam (Comments.approve).",
        tags={"comments"},
    )
    mcp.tool(
        delete_comment,
        name="blogger_delete_comment",
        description="Delete a comment permanently. Requires confirm=true.",
        tags={"comments"},
    )
