"""Label / content helper MCP tools.

``blogger_list_labels`` aggregates unique labels from Posts.list — there is no
Labels resource in Blogger API v3.
``blogger_get_post_url`` returns the ``url`` field from Posts.get.
``blogger_search_posts`` uses Posts.search.
"""

from __future__ import annotations

from typing import Annotated, Any

from fastmcp import FastMCP
from pydantic import Field

from blogger_mcp.exceptions import NotFoundError, ValidationError
from blogger_mcp.tools.deps import get_blogger_client
from blogger_mcp.tools.serialize import model_to_dict


def list_labels(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
) -> dict[str, Any]:
    """List unique labels used on a blog's posts (derived from Posts.list)."""
    client = get_blogger_client()
    labels = client.list_labels(blog_id)
    return {"labels": labels, "blog_id": blog_id}


def get_post_url(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    post_id: Annotated[str, Field(min_length=1, description="Blogger post ID")],
) -> dict[str, Any]:
    """Return the public URL for a post (Posts.get ``url`` field)."""
    client = get_blogger_client()
    post = client.get_post(blog_id, post_id)
    if not post.url:
        raise NotFoundError(
            f"Post {post_id} has no public URL (drafts may lack a permalink).",
            resource="post.url",
        )
    return {"blog_id": blog_id, "post_id": post_id, "url": post.url}


def search_posts(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    query: Annotated[str, Field(min_length=1, description="Search query (Posts.search q).")],
) -> dict[str, Any]:
    """Search posts on a blog (Posts.search)."""
    if not query.strip():
        raise ValidationError("query is required")
    client = get_blogger_client()
    posts = client.search_posts(blog_id, query.strip())
    return {
        "posts": [model_to_dict(post) for post in posts],
        "blog_id": blog_id,
        "query": query.strip(),
    }


def register_label_tools(mcp: FastMCP) -> None:
    """Register label/content helper tools on a FastMCP server."""
    mcp.tool(
        list_labels,
        name="blogger_list_labels",
        description=(
            "List unique labels on a blog by scanning posts (no Labels resource in Blogger API v3)."
        ),
        tags={"labels"},
    )
    mcp.tool(
        get_post_url,
        name="blogger_get_post_url",
        description="Get the public permalink URL for a post (Posts.get url field).",
        tags={"posts", "labels"},
    )
    mcp.tool(
        search_posts,
        name="blogger_search_posts",
        description="Search posts on a blog (Blogger API Posts.search).",
        tags={"posts", "labels"},
    )
