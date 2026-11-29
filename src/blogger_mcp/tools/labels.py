"""Label / content helper MCP tools (Stage 1 stubs)."""

from __future__ import annotations


def list_labels(blog_id: str) -> list[str]:
    """List labels used on a blog.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_list_labels is not implemented yet (Stage 4).")


def get_post_url(blog_id: str, post_id: str) -> str:
    """Return the public URL for a post.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_get_post_url is not implemented yet (Stage 4).")


def search_posts(blog_id: str, query: str) -> list[dict]:
    """Search posts on a blog.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_search_posts is not implemented yet (Stage 4).")
