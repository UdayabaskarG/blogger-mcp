"""Page MCP tools (Stage 1 stubs)."""

from __future__ import annotations


def list_pages(blog_id: str) -> list[dict]:
    """List pages for a blog.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_list_pages is not implemented yet (Stage 4).")


def get_page(blog_id: str, page_id: str) -> dict:
    """Get a single page.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_get_page is not implemented yet (Stage 4).")


def create_page(blog_id: str, title: str, content: str) -> dict:
    """Create a page.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_create_page is not implemented yet (Stage 4).")


def update_page(blog_id: str, page_id: str, **fields: object) -> dict:
    """Update a page.

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_update_page is not implemented yet (Stage 4).")


def delete_page(blog_id: str, page_id: str, *, confirm: bool = False) -> None:
    """Delete a page (requires confirmation).

    Raises:
        NotImplementedError: Stage 1 stub.
    """
    raise NotImplementedError("blogger_delete_page is not implemented yet (Stage 4).")
