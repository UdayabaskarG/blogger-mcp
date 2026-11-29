"""Post resource model aligned with Blogger API v3 fields we expose."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PostBlogRef(BaseModel):
    """Nested blog reference on a posts resource."""

    id: str | None = None


class PostAuthor(BaseModel):
    """Author block from a posts resource."""

    id: str | None = None
    display_name: str | None = Field(default=None, alias="displayName")
    url: str | None = None

    model_config = {"populate_by_name": True}


class Post(BaseModel):
    """Blogger post resource (subset of documented fields)."""

    id: str = Field(description="Blogger post ID")
    kind: str | None = None
    blog: PostBlogRef | None = None
    blog_id: str | None = Field(
        default=None,
        description="Convenience parent blog ID (from nested blog.id when present).",
    )
    title: str | None = None
    content: str | None = None
    status: str | None = Field(default=None, description="LIVE | DRAFT | SCHEDULED")
    url: str | None = None
    self_link: str | None = Field(default=None, alias="selfLink")
    published: str | None = None
    updated: str | None = None
    labels: list[str] = Field(default_factory=list)
    author: PostAuthor | None = None

    model_config = {"populate_by_name": True}

    @classmethod
    def from_api(cls, data: dict) -> Post:
        """Build a Post from a raw Blogger API posts resource dict."""
        payload = dict(data)
        blog = payload.get("blog") or {}
        if "blog_id" not in payload and isinstance(blog, dict):
            payload["blog_id"] = blog.get("id")
        if payload.get("labels") is None:
            payload["labels"] = []
        return cls.model_validate(payload)
