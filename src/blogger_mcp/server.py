"""MCP server entry point for blogger-mcp (FastMCP)."""

from __future__ import annotations

import logging

from fastmcp import FastMCP

from blogger_mcp import __version__
from blogger_mcp.config import load_settings
from blogger_mcp.tools.blogs import register_blog_tools
from blogger_mcp.tools.posts import register_post_tools

logger = logging.getLogger(__name__)

STAGE3_TOOL_NAMES = frozenset(
    {
        "blogger_list_blogs",
        "blogger_get_blog",
        "blogger_list_posts",
        "blogger_get_post",
        "blogger_create_post",
        "blogger_update_post",
        "blogger_publish_post",
        "blogger_delete_post",
    }
)


def create_server() -> FastMCP:
    """Create the FastMCP server with Stage 3 blog and post tools registered."""
    mcp = FastMCP(
        name="blogger-mcp",
        instructions=(
            "Manage Google Blogger blogs and posts via the Blogger API v3. "
            "New posts are created as drafts. Publishing or deleting a post "
            "requires confirm=true on blogger_publish_post / blogger_delete_post."
        ),
        version=__version__,
        mask_error_details=True,
    )
    register_blog_tools(mcp)
    register_post_tools(mcp)
    return mcp


def main() -> None:
    """Console-script entry point for ``blogger-mcp`` (STDIO transport)."""
    settings = load_settings()
    server = create_server()
    logger.info(
        "Starting blogger-mcp %s (transport=%s)",
        __version__,
        settings.transport,
    )
    # Stage 5 will add Streamable HTTP; Stage 3 uses STDIO for local MCP clients.
    if settings.transport == "http":
        server.run(transport="http", host=settings.host, port=settings.port)
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    main()
