"""Post MCP tools — list/get/create/update/publish/delete.

Creates are drafts by default. Publish and delete require ``confirm=True``.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from pydantic import Field

from blogger_mcp.exceptions import ValidationError
from blogger_mcp.tools.deps import get_blogger_client
from blogger_mcp.tools.serialize import model_to_dict

PostStatus = Literal["draft", "live", "scheduled"]


def list_posts(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    status: Annotated[
        PostStatus | None,
        Field(
            default=None,
            description="Optional filter: draft, live, or scheduled (Blogger API status).",
        ),
    ] = None,
    max_results: Annotated[
        int | None,
        Field(default=None, ge=1, le=500, description="Maximum posts to return."),
    ] = None,
    page_token: Annotated[
        str | None,
        Field(default=None, description="Pagination token from a previous list call."),
    ] = None,
    labels: Annotated[
        str | None,
        Field(
            default=None,
            description="Comma-separated label filter (Blogger API labels param).",
        ),
    ] = None,
    fetch_bodies: Annotated[
        bool,
        Field(default=True, description="Include post HTML bodies (API fetchBodies)."),
    ] = True,
) -> dict[str, Any]:
    """List posts for a blog (Posts.list)."""
    client = get_blogger_client()
    posts, next_token = client.list_posts(
        blog_id,
        status=status,
        max_results=max_results,
        page_token=page_token,
        labels=labels,
        fetch_bodies=fetch_bodies,
    )
    return {
        "posts": [model_to_dict(post) for post in posts],
        "next_page_token": next_token,
    }


def get_post(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
) -> dict[str, Any]:
    """Get a single post (Posts.get)."""
    client = get_blogger_client()
    post = client.get_post(blog_id, post_id)
    return {"post": model_to_dict(post)}


def create_post(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    title: Annotated[str, Field(min_length=1, description="Post title")],
    content: Annotated[str, Field(min_length=1, description="Post HTML content")],
    labels: Annotated[
        list[str] | None,
        Field(default=None, description="Optional labels for the post."),
    ] = None,
) -> dict[str, Any]:
    """Create a post as a **draft** (Posts.insert with isDraft=true).

    Publishing requires a separate ``blogger_publish_post`` call with confirm=true.
    """
    body: dict[str, Any] = {"title": title, "content": content}
    if labels is not None:
        body["labels"] = labels

    client = get_blogger_client()
    post = client.insert_post(blog_id, body, is_draft=True)
    return {"post": model_to_dict(post), "created_as_draft": True}


def update_post(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    title: Annotated[
        str | None,
        Field(default=None, description="New title (omit to leave unchanged)."),
    ] = None,
    content: Annotated[
        str | None,
        Field(default=None, description="New HTML content (omit to leave unchanged)."),
    ] = None,
    labels: Annotated[
        list[str] | None,
        Field(default=None, description="Replace labels (omit to leave unchanged)."),
    ] = None,
) -> dict[str, Any]:
    """Partially update a post (Posts.patch). Does not publish."""
    body: dict[str, Any] = {}
    if title is not None:
        if not title.strip():
            raise ValidationError("title must not be empty when provided")
        body["title"] = title
    if content is not None:
        if not content.strip():
            raise ValidationError("content must not be empty when provided")
        body["content"] = content
    if labels is not None:
        body["labels"] = labels
    if not body:
        raise ValidationError("Provide at least one of title, content, or labels to update.")

    client = get_blogger_client()
    post = client.patch_post(blog_id, post_id, body)
    return {"post": model_to_dict(post)}


def publish_post(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    confirm: Annotated[
        bool,
        Field(
            default=False,
            description="Must be true to publish. Refuses otherwise.",
        ),
    ] = False,
    publish_date: Annotated[
        str | None,
        Field(
            default=None,
            description="Optional RFC 3339 publishDate for scheduling (API publishDate).",
        ),
    ] = None,
) -> dict[str, Any]:
    """Publish a draft post (Posts.publish). Requires ``confirm=true``."""
    if not confirm:
        return {
            "published": False,
            "refused": True,
            "message": "blogger_publish_post refused: set confirm=true to publish this post.",
            "blog_id": blog_id,
            "post_id": post_id,
            "requires_confirm": True,
        }
    client = get_blogger_client()
    post = client.publish_post(blog_id, post_id, publish_date=publish_date)
    return {"post": model_to_dict(post), "published": True}


def delete_post(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
    confirm: Annotated[
        bool,
        Field(
            default=False,
            description="Must be true to delete. Refuses otherwise.",
        ),
    ] = False,
) -> dict[str, Any]:
    """Delete a post (Posts.delete). Requires ``confirm=true``."""
    if not confirm:
        return {
            "deleted": False,
            "refused": True,
            "message": "blogger_delete_post refused: set confirm=true to delete this post.",
            "blog_id": blog_id,
            "post_id": post_id,
            "requires_confirm": True,
        }
    client = get_blogger_client()
    client.delete_post(blog_id, post_id)
    return {"deleted": True, "blog_id": blog_id, "post_id": post_id}


def register_post_tools(mcp: FastMCP) -> None:
    """Register post tools on a FastMCP server for discovery."""
    mcp.tool(
        list_posts,
        name="blogger_list_posts",
        description="List posts for a blog. Optionally filter by status, labels, or page.",
        tags={"posts"},
    )
    mcp.tool(
        get_post,
        name="blogger_get_post",
        description="Get a single Blogger post by blog ID and post ID.",
        tags={"posts"},
    )
    mcp.tool(
        create_post,
        name="blogger_create_post",
        description=(
            "Create a new post as a draft (never publishes). "
            "Use blogger_publish_post with confirm=true to publish."
        ),
        tags={"posts"},
    )
    mcp.tool(
        update_post,
        name="blogger_update_post",
        description="Update a post's title, content, and/or labels (does not publish).",
        tags={"posts"},
    )
    mcp.tool(
        publish_post,
        name="blogger_publish_post",
        description=(
            "Publish a draft post. Requires confirm=true. "
            "Optional publish_date schedules publication (RFC 3339)."
        ),
        tags={"posts"},
    )
    mcp.tool(
        delete_post,
        name="blogger_delete_post",
        description="Delete a post permanently. Requires confirm=true.",
        tags={"posts"},
    )
