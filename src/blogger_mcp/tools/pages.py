"""Page MCP tools — list/get/create/update/delete (Blogger API v3 Pages)."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from pydantic import Field

from blogger_mcp.exceptions import ValidationError
from blogger_mcp.tools.deps import get_blogger_client
from blogger_mcp.tools.serialize import model_to_dict

PageStatus = Literal["draft", "live", "imported"]


def list_pages(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    status: Annotated[
        PageStatus | None,
        Field(
            default=None,
            description="Optional filter: draft, live, or imported (Pages.list status).",
        ),
    ] = None,
    fetch_bodies: Annotated[
        bool,
        Field(default=True, description="Include page HTML bodies (API fetchBodies)."),
    ] = True,
) -> dict[str, Any]:
    """List pages for a blog (Pages.list)."""
    client = get_blogger_client()
    pages = client.list_pages(blog_id, status=status, fetch_bodies=fetch_bodies)
    return {"pages": [model_to_dict(page) for page in pages]}


def get_page(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    page_id: Annotated[str, Field(min_length=1, description="Blogger page ID")],
) -> dict[str, Any]:
    """Get a single page (Pages.get)."""
    client = get_blogger_client()
    page = client.get_page(blog_id, page_id)
    return {"page": model_to_dict(page)}


def create_page(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    title: Annotated[str, Field(min_length=1, description="Page title")],
    content: Annotated[str, Field(min_length=1, description="Page HTML content")],
) -> dict[str, Any]:
    """Create a page as a **draft** (Pages.insert with isDraft=true)."""
    client = get_blogger_client()
    page = client.insert_page(
        blog_id,
        {"title": title, "content": content},
        is_draft=True,
    )
    return {"page": model_to_dict(page), "created_as_draft": True}


def update_page(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    page_id: Annotated[str, Field(min_length=1, description="Blogger page ID")],
    title: Annotated[
        str | None,
        Field(default=None, description="New title (omit to leave unchanged)."),
    ] = None,
    content: Annotated[
        str | None,
        Field(default=None, description="New HTML content (omit to leave unchanged)."),
    ] = None,
) -> dict[str, Any]:
    """Partially update a page (Pages.patch)."""
    body: dict[str, Any] = {}
    if title is not None:
        if not title.strip():
            raise ValidationError("title must not be empty when provided")
        body["title"] = title
    if content is not None:
        if not content.strip():
            raise ValidationError("content must not be empty when provided")
        body["content"] = content
    if not body:
        raise ValidationError("Provide at least one of title or content to update.")

    client = get_blogger_client()
    page = client.patch_page(blog_id, page_id, body)
    return {"page": model_to_dict(page)}


def delete_page(
    blog_id: Annotated[str, Field(min_length=1, description="Blogger blog ID")],
    page_id: Annotated[str, Field(min_length=1, description="Blogger page ID")],
    confirm: Annotated[
        bool,
        Field(
            default=False,
            description="Must be true to delete. Refuses otherwise.",
        ),
    ] = False,
) -> dict[str, Any]:
    """Delete a page (Pages.delete). Requires ``confirm=true``."""
    if not confirm:
        return {
            "deleted": False,
            "refused": True,
            "message": "blogger_delete_page refused: set confirm=true to delete this page.",
            "blog_id": blog_id,
            "page_id": page_id,
            "requires_confirm": True,
        }
    client = get_blogger_client()
    client.delete_page(blog_id, page_id)
    return {"deleted": True, "blog_id": blog_id, "page_id": page_id}


def register_page_tools(mcp: FastMCP) -> None:
    """Register page tools on a FastMCP server for discovery."""
    mcp.tool(
        list_pages,
        name="blogger_list_pages",
        description="List pages for a blog (Blogger API Pages.list).",
        tags={"pages"},
    )
    mcp.tool(
        get_page,
        name="blogger_get_page",
        description="Get a Blogger page by blog ID and page ID.",
        tags={"pages"},
    )
    mcp.tool(
        create_page,
        name="blogger_create_page",
        description="Create a new page as a draft (Pages.insert isDraft=true).",
        tags={"pages"},
    )
    mcp.tool(
        update_page,
        name="blogger_update_page",
        description="Update a page's title and/or content (Pages.patch).",
        tags={"pages"},
    )
    mcp.tool(
        delete_page,
        name="blogger_delete_page",
        description="Delete a page permanently. Requires confirm=true.",
        tags={"pages"},
    )
