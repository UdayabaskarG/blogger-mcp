"""Comment MCP tools (Stage 1 stubs).

Only tools confirmed against Blogger API v3 will be implemented later.
"""

from __future__ import annotations


def list_comments(blog_id: str, post_id: str) -> list[dict]:
    """List comments on a post.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_list_comments is not implemented yet (Stage 4).")


def get_comment(blog_id: str, post_id: str, comment_id: str) -> dict:
    """Get a single comment.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_get_comment is not implemented yet (Stage 4).")


def approve_comment(
    blog_id: str, post_id: str, comment_id: str, *, confirm: bool = False
) -> dict:
    """Approve a comment if the API supports it.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_approve_comment is not implemented yet (Stage 4).")


def delete_comment(
    blog_id: str, post_id: str, comment_id: str, *, confirm: bool = False
) -> None:
    """Delete a comment (requires confirmation).

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_delete_comment is not implemented yet (Stage 4).")
