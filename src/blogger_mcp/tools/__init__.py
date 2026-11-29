"""MCP tool modules for Blogger operations."""

from blogger_mcp.tools.blogs import get_blog, list_blogs, register_blog_tools
from blogger_mcp.tools.comments import (
    approve_comment,
    delete_comment,
    get_comment,
    list_comments,
    register_comment_tools,
)
from blogger_mcp.tools.labels import (
    get_post_url,
    list_labels,
    register_label_tools,
    search_posts,
)
from blogger_mcp.tools.pages import (
    create_page,
    delete_page,
    get_page,
    list_pages,
    register_page_tools,
    update_page,
)
from blogger_mcp.tools.posts import (
    create_post,
    delete_post,
    get_post,
    list_posts,
    publish_post,
    register_post_tools,
    update_post,
)

__all__ = [
    "list_blogs",
    "get_blog",
    "list_posts",
    "get_post",
    "create_post",
    "update_post",
    "publish_post",
    "delete_post",
    "list_pages",
    "get_page",
    "create_page",
    "update_page",
    "delete_page",
    "list_comments",
    "get_comment",
    "approve_comment",
    "delete_comment",
    "list_labels",
    "get_post_url",
    "search_posts",
    "register_blog_tools",
    "register_post_tools",
    "register_page_tools",
    "register_comment_tools",
    "register_label_tools",
]
