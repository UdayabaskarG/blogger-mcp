"""MCP server entry point for blogger-mcp (FastMCP)."""

from __future__ import annotations

import logging
import sys

from fastmcp import FastMCP
from fastmcp.server.auth import AuthProvider

from blogger_mcp import __version__
from blogger_mcp.config import configure_logging, load_settings
from blogger_mcp.tools.blogs import register_blog_tools
from blogger_mcp.tools.comments import register_comment_tools
from blogger_mcp.tools.labels import register_label_tools
from blogger_mcp.tools.pages import register_page_tools
from blogger_mcp.tools.posts import register_post_tools
from blogger_mcp.transport import (
    apply_cli_overrides,
    build_http_auth,
    parse_args,
    run_transport,
)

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

STAGE4_TOOL_NAMES = frozenset(
    {
        "blogger_list_pages",
        "blogger_get_page",
        "blogger_create_page",
        "blogger_update_page",
        "blogger_delete_page",
        "blogger_list_comments",
        "blogger_get_comment",
        "blogger_approve_comment",
        "blogger_delete_comment",
        "blogger_list_labels",
        "blogger_get_post_url",
        "blogger_search_posts",
    }
)

ALL_TOOL_NAMES = STAGE3_TOOL_NAMES | STAGE4_TOOL_NAMES


def create_server(*, auth: AuthProvider | None = None) -> FastMCP:
    """Create the FastMCP server with all registered tools.

    Args:
        auth: Optional FastMCP auth provider (required for remote HTTP in production).
    """
    mcp = FastMCP(
        name="blogger-mcp",
        instructions=(
            "Manage Google Blogger via the Blogger API v3: blogs, posts, pages, "
            "comments, labels, and search. New posts/pages are created as drafts. "
            "Publishing or deleting posts/pages/comments requires confirm=true on "
            "the corresponding tool."
        ),
        version=__version__,
        # Project exceptions are already sanitized for user-facing MCP output.
        # Leave unexpected crashes visible during local use/tests instead of
        # collapsing expected refusals into a generic internal tool failure.
        mask_error_details=False,
        auth=auth,
    )
    register_blog_tools(mcp)
    register_post_tools(mcp)
    register_page_tools(mcp)
    register_comment_tools(mcp)
    register_label_tools(mcp)
    return mcp


def main(argv: list[str] | None = None) -> None:
    """Console-script entry point for ``blogger-mcp``."""
    args = parse_args(argv)
    settings = apply_cli_overrides(load_settings(), args)
    configure_logging(settings.log_level)

    auth = None
    if settings.transport == "http":
        auth = build_http_auth(settings)

    server = create_server(auth=auth)
    logger.info(
        "Starting blogger-mcp %s (transport=%s)",
        __version__,
        settings.transport,
    )
    run_transport(server, settings, show_banner=args.banner)


if __name__ == "__main__":
    main(sys.argv[1:])
