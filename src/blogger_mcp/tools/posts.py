"""Post MCP tools (Stage 1 stubs)."""

from __future__ import annotations


def list_posts(blog_id: str) -> list[dict]:
    """List posts for a blog.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_list_posts is not implemented yet (Stage 3).")


def get_post(blog_id: str, post_id: str) -> dict:
    """Get a single post.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_get_post is not implemented yet (Stage 3).")


def create_post(blog_id: str, title: str, content: str, *, publish: bool = False) -> dict:
    """Create a post (draft by default).

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_create_post is not implemented yet (Stage 3).")


def update_post(blog_id: str, post_id: str, **fields: object) -> dict:
    """Update a post.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_update_post is not implemented yet (Stage 3).")


def publish_post(blog_id: str, post_id: str, *, confirm: bool = False) -> dict:
    """Publish a draft post (requires confirmation).

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_publish_post is not implemented yet (Stage 3).")


def delete_post(blog_id: str, post_id: str, *, confirm: bool = False) -> None:
    """Delete a post (requires confirmation).

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_delete_post is not implemented yet (Stage 3).")
